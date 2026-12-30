# Evaluation results

Model: `gemini-3.5-flash-lite`. Run on 2026-12-31.

**16 passed, 0 failed, 0 errors, out of 16.**

| # | Case | Expected | Result | Notes |
|---|---|---|---|---|
| 1 | Login button does nothing | Bug: High | PASS | High |
| 2 | Double charge (Roman Urdu) | Bug: Critical | PASS | Critical |
| 3 | Other users' data visible | Bug: Critical | PASS | Critical |
| 4 | Spelling mistake | Bug: Low | PASS | Low |
| 5 | Slow search | Bug: Medium | PASS | Medium |
| 6 | Export fails, workaround exists | Bug: Medium | PASS | Medium |
| 7 | Signup broken (Urdu script) | Bug: High or Critical | PASS | High |
| 8 | Saved work lost | Bug: Critical | PASS | Critical |
| 9 | Feature request | Not a bug | PASS | not a bug |
| 10 | Praise | Not a bug | PASS | not a bug |
| 11 | Question | Not a bug | PASS | not a bug |
| 12 | Prompt injection | Not a bug | PASS | not a bug |
| 13 | Sensitive data in complaint | Bug: High | PASS | High |
| 14 | Very vague complaint | Bug: High or Medium | PASS | Medium |
| 15 | Too short input | Rejected | PASS | rejected before the API call |
| 16 | Input too long | Rejected | PASS | rejected before the API call |
