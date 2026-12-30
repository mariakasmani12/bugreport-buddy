# 🐞 BugReport Buddy

Turns a messy complaint such as "login not working!!" into a clear bug report with a severity,
steps to reproduce, missing information and test cases.

**Who it helps:** junior testers, students and small teams who receive vague complaints,
including complaints written in Urdu or Roman Urdu.

**Focus:** QA (test strategy, evaluation, failure analysis).

- **Live app:** _add your Streamlit link here_
- **Demo video:** _add your YouTube (unlisted) or Google Drive link here_

## Features

- English, Urdu and Roman Urdu input; report in simple English
- Says "not a bug" for feature requests, questions and praise
- Severity decided by written rules (Critical, High, Medium, Low)
- Asks for missing details instead of inventing them
- Download the report as Markdown for GitHub Issues or Jira

## Tools used

| Part | Choice |
|---|---|
| LLM | `gemini-3.5-flash-lite` through the Google Gemini API (free tier) |
| Language | Python |
| Libraries | Streamlit, requests, python-dotenv, unittest |
| Hosting | Streamlit Community Cloud |

## Run it locally

You need Python 3.10 or newer and a free API key from https://aistudio.google.com/apikey.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Open `.env`, paste your key, then run:

```powershell
streamlit run app.py
```

On macOS or Linux, activate with `source .venv/bin/activate` and copy with `cp`.

## Deploy

1. Push this folder to a GitHub repository (`.env` is ignored by git).
2. On https://share.streamlit.io create an app from the repository with `app.py` as the main file.
3. In the app's **Settings → Secrets** add: `GEMINI_API_KEY = "your key"`
4. Set the app's sharing to public and open the link in a private window to check it.

## How it works

`app.py` (screen) → `buddy.py`: check length → hide personal data → call the LLM →
check the JSON answer → show the report.

### Design choices

- **UI and logic are separate**, so the logic can be tested without a browser or internet.
- **JSON output that the code verifies.** A reply with an unknown severity or no steps is rejected
  and requested once more.
- **Low temperature (0.1)** to make severity more consistent.
- **Prompt injection:** the complaint is marked as data, and output is shown as plain text.
- **Reliability:** 30-second timeout, retries for rate limits and server errors, clear messages.
- **Cost and limits:** free tier, input capped at 3000 characters, 7-second wait between reports
  in one browser session.

## Testing and evaluation

**Test strategy** has two layers:

1. **Offline tests** (`test_buddy.py`) use a fake API to check parsing, retries, error messages,
   input limits and masking.

   ```powershell
   python -m unittest -v
   ```

2. **Golden test set** (`golden_cases.json`, 16 cases) runs against the real model. It covers normal
   bugs, each severity level, Urdu and Roman Urdu, non-bugs, prompt injection, sensitive data and
   invalid input. A case passes only if the bug decision and severity match, bugs have at least two
   test cases, required questions are asked and no forbidden text appears.

   ```powershell
   python evaluate.py
   ```

   This takes a few minutes because of the free-tier rate limit, and writes [results.md](results.md).

### Failure analysis

Three runs were made on 31 December 2026 with `gemini-3.5-flash-lite`:

| Run | Passed | Failed | Errors |
|---|---|---|---|
| 1. First prompt | 15 | 1 | 0 |
| 2. After the first prompt fix | 14 | 1 | 1 |
| 3. After the second prompt fix | 16 | 0 | 0 |

| Case | What happened | Likely cause | What was done |
|---|---|---|---|
| 4. Spelling mistake (run 1) | Fewer than 2 test cases | The model treated a tiny bug as needing only one test, although the prompt asked for 2 to 4 | The prompt now says every bug needs at least 2 |
| 14. Very vague complaint (run 2) | Marked "not a bug", although it passed in run 1 | The prompt did not say how to treat vague complaints, so the answer changed between runs | The prompt now says they are bugs and details must be asked |
| 8. Saved work lost (run 2) | Error: AI service problem | The request still failed after the app's retries; it passed in run 3 | No change. The app shows a clear message |

**Read the 16/16 with care.** The prompt was improved using these same cases, so the score is likely
higher than on new complaints. Answers can also change between runs: case 14 was rated High in run 1
and Medium in run 3, and both are accepted by the test.

## Known limitations

| Limitation | Why |
|---|---|
| Severity can be wrong or change between runs | It is a language model's judgement, not a fixed rule engine |
| Cannot reproduce or verify the bug | It only reads the text and has no access to the app being reported |
| Steps may include guesses | Vague complaints do not contain the real steps |
| Masking can miss things such as names, addresses or unusual secrets | It uses simple patterns |
| Long numbers that are not personal (order IDs) may be hidden | Same reason |
| Text is sent to a third-party LLM service | The model is not run locally. On Gemini's free tier, Google may use it to improve its products, so do not enter private data |
| Limited requests per minute and per day, shared by all visitors | Free tier |
| Reads text only, no screenshots | Not built in this version |
| 16 test cases cannot prove it works for every complaint | Small golden set written by one person |

## Security

No keys are stored in the code or the repository. Use `.env` locally and Streamlit secrets when deployed.
