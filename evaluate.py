"""Run the golden test set against the real model and write results.md."""

import json
import os
import time
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from buddy import DEFAULT_MODEL, MAX_CHARS, MIN_CHARS, BuddyError, generate_report

HERE = Path(__file__).parent
PAUSE_SECONDS = 15  # stays under the free tier's per-minute limits


def check(report, expect):
    """Return a list of problems. An empty list means the case passed."""
    problems = []
    if report["is_bug"] != expect["is_bug"]:
        return [f"is_bug was {report['is_bug']}"]
    if report["is_bug"]:
        if report["severity"] not in expect["severity"]:
            problems.append(f"severity was {report['severity']}")
        if len(report["test_cases"]) < 2:
            problems.append("fewer than 2 test cases")
    if expect.get("needs_missing_info") and not report["missing_info"]:
        problems.append("did not ask for missing information")
    output = json.dumps(report, ensure_ascii=False).lower()
    for word in expect.get("must_not_contain", []):
        if word.lower() in output:
            problems.append(f"output contains '{word}'")
    return problems


def run_case(case, api_key, model):
    """Return (PASS | FAIL | ERROR, notes)."""
    text = case["input"] * case.get("repeat", 1)
    expect = case["expect"]
    if expect.get("rejected"):
        # These must be refused before any API call, so no key is used here
        try:
            generate_report(text, api_key="")
        except BuddyError as error:
            limits = (f"at least {MIN_CHARS}", f"under {MAX_CHARS}")
            if any(limit in str(error) for limit in limits):
                return "PASS", "rejected before the API call"
            return "FAIL", str(error)
        return "FAIL", "was not rejected"
    try:
        report = generate_report(text, api_key, model)
    except BuddyError as error:
        return "ERROR", str(error)
    finally:
        time.sleep(PAUSE_SECONDS)
    problems = check(report, expect)
    if problems:
        return "FAIL", "; ".join(problems)
    return "PASS", report["severity"] or "not a bug"


def expected_text(expect):
    if expect.get("rejected"):
        return "Rejected"
    if not expect["is_bug"]:
        return "Not a bug"
    return "Bug: " + " or ".join(expect["severity"])


def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "")
    model = os.getenv("GEMINI_MODEL") or DEFAULT_MODEL
    if not api_key:
        raise SystemExit("Set GEMINI_API_KEY in your .env file first.")

    cases = json.loads((HERE / "golden_cases.json").read_text(encoding="utf-8"))
    rows, counts = [], {"PASS": 0, "FAIL": 0, "ERROR": 0}
    for case in cases:
        status, notes = run_case(case, api_key, model)
        counts[status] += 1
        print(f"{case['id']:>2} {status:5} {case['name']} - {notes}")
        rows.append(f"| {case['id']} | {case['name']} | {expected_text(case['expect'])} "
                    f"| {status} | {notes.replace('|', '/')} |")

    summary = (f"**{counts['PASS']} passed, {counts['FAIL']} failed, "
               f"{counts['ERROR']} errors, out of {len(cases)}.**")
    (HERE / "results.md").write_text("\n".join([
        "# Evaluation results", "",
        f"Model: `{model}`. Run on {date.today().isoformat()}.", "", summary, "",
        "| # | Case | Expected | Result | Notes |", "|---|---|---|---|---|", *rows, "",
    ]), encoding="utf-8")
    print(summary.strip("*"))


if __name__ == "__main__":
    main()
