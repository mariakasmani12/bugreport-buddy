"""Offline tests: no API key and no internet needed. Run: python -m unittest -v"""

import json
import unittest

import requests

from buddy import BuddyError, generate_report, mask_sensitive, parse_report, to_markdown

GOOD = {
    "is_bug": True, "reason": "Login is blocked.", "title": "Login button does nothing",
    "severity": "high", "steps": ["Open the app", "Press Login"],
    "expected": "User is logged in", "actual": "Nothing happens", "missing_info": ["Which browser?"],
    "test_cases": [{"title": "Valid login", "steps": ["Enter details", "Press Login"],
                    "expected": "Home page opens"}],
}


class FakeResponse:
    def __init__(self, status, content=""):
        self.status_code = status
        self.content = content
        self.text = content

    def json(self):
        return {"choices": [{"message": {"content": self.content}}]}


def fake_api(*results):
    """Return a fake requests.post that gives these results one by one."""
    queue, calls = list(results), []

    def post(url, **kwargs):
        calls.append(kwargs)
        result = queue.pop(0)
        if isinstance(result, Exception):
            raise result
        return result

    post.calls = calls
    return post


def run(post, text="login is not working at all"):
    return generate_report(text, "test-key", post=post, sleep=lambda seconds: None)


class BuddyTests(unittest.TestCase):
    def test_good_answer(self):
        report = run(fake_api(FakeResponse(200, json.dumps(GOOD))))
        self.assertEqual(report["severity"], "High")
        self.assertIn("TC1: Valid login", to_markdown(report))

    def test_answer_in_code_fence(self):
        self.assertTrue(parse_report("```json\n" + json.dumps(GOOD) + "\n```")["is_bug"])

    def test_bad_answers_are_refused(self):
        for raw in ["", "sorry", "{}", '{"is_bug": "yes"}',
                    json.dumps({**GOOD, "severity": "Huge"}), json.dumps({**GOOD, "steps": []})]:
            with self.assertRaises(BuddyError, msg=raw):
                parse_report(raw)

    def test_bad_answer_is_retried_once(self):
        post = fake_api(FakeResponse(200, "oops"), FakeResponse(200, json.dumps(GOOD)))
        self.assertTrue(run(post)["is_bug"])
        self.assertEqual(len(post.calls), 2)

    def test_rate_limit_then_success(self):
        post = fake_api(FakeResponse(429), FakeResponse(200, json.dumps(GOOD)))
        self.assertTrue(run(post)["is_bug"])

    def test_timeout_gives_friendly_message(self):
        post = fake_api(*[requests.Timeout()] * 3)
        with self.assertRaisesRegex(BuddyError, "too long"):
            run(post)

    def test_wrong_key_is_not_retried(self):
        post = fake_api(FakeResponse(401))
        with self.assertRaisesRegex(BuddyError, "rejected"):
            run(post)
        self.assertEqual(len(post.calls), 1)

    def test_wrong_gemini_key_returns_400(self):
        post = fake_api(FakeResponse(400, "API key not valid"))
        with self.assertRaisesRegex(BuddyError, "rejected"):
            run(post)
        self.assertEqual(len(post.calls), 1)

    def test_missing_key(self):
        with self.assertRaisesRegex(BuddyError, "No API key"):
            generate_report("login is not working at all", "")

    def test_input_limits(self):
        for text in ["", "   ", "help", "x" * 3001]:
            with self.assertRaises(BuddyError):
                run(fake_api(), text)

    def test_sensitive_data_is_not_sent(self):
        post = fake_api(FakeResponse(200, json.dumps(GOOD)))
        run(post, "a@b.com password: Secret123 phone 0300-1234567 cannot log in")
        sent = post.calls[0]["json"]["messages"][1]["content"]
        for secret in ["a@b.com", "Secret123", "0300-1234567"]:
            self.assertNotIn(secret, sent)

    def test_normal_text_is_not_masked(self):
        text = "Error 404 appears after 30 seconds on version 2.5.1"
        self.assertEqual(mask_sensitive(text), text)


if __name__ == "__main__":
    unittest.main()
