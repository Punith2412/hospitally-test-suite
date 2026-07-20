# Hospitally — QA Test Suite

A complete manual + automated QA test suite built against the real
[Hospitally](https://github.com/Punith2412/HOSPITALLY) Flask application
(Emergency Blood Donation Platform).

This is a **testing project**, not a dev project — the goal was to test an
existing real application end-to-end: write a test plan, design manual test
cases, find and log real bugs, and automate both API-level and browser-level
checks.

## What's inside

```
Hospitally-QA-TestSuite/
├── app/                     # copy of the app under test (from HOSPITALLY repo)
├── test_plan.md             # scope, approach, entry/exit criteria
├── test_cases.xlsx          # 28 manual test cases (functional, negative, security, boundary)
├── bug_report.xlsx          # 10 real bugs found, with severity/priority
├── tests/
│   ├── test_app_routes.py   # PyTest + Flask test client (route/API-level, mocked DB)
│   └── test_ui_selenium.py  # Selenium (real browser, real DB, full end-to-end flow)
├── report.html              # generated PyTest HTML report (route-level suite)
├── requirements.txt
└── README.md
```

## Key findings (summary)

Testing the real app surfaced **10 bugs**, including 2 critical ones:

| Severity | Bug |
|---|---|
| **Critical** | `/dashboard` has no authentication check at all — accessible to anyone without logging in |
| **Critical** | Admin password is compared in plaintext (`password == "1234"`), not hashed |
| High | Donor form doesn't actually redirect after a successful submit (`redirect("/")` called without `return`) |
| High | Missing required form fields cause a raw, unhandled server error instead of a friendly validation message |
| Medium | No server-side validation on age, units, dates, blood group, email, or phone format |
| Medium | Unhandled DB connection failures crash the app with a raw traceback shown to the user |
| Medium | Shared global DB cursor is not thread-safe under concurrent requests |
| Low | No duplicate-donor check on repeat submissions |

Full details, repro steps, and expected vs. actual behavior are in
`bug_report.xlsx` and `test_cases.xlsx`.

What was confirmed **safe**: SQL injection attempts against both the login
and donor-name fields did not succeed, since the app uses parameterized
queries for DB inserts and a plain string comparison for login (not a raw
SQL query).

## How to run this yourself

### 1. Route-level tests (no DB/browser needed — mocked)

```bash
pip install -r requirements.txt
pytest tests/test_app_routes.py -v --html=report.html --self-contained-html
```

This runs in seconds and checks route behavior, status codes, and
DB-call correctness using a mocked Postgres connection — good for quick
sanity checks and CI.

### 2. Full end-to-end UI tests (real DB + real browser)

Set up Postgres:

```sql
CREATE DATABASE hemotrix;
CREATE TABLE donor (
    id SERIAL PRIMARY KEY, name TEXT, age TEXT, gender TEXT,
    blood_group TEXT, phone TEXT, email TEXT, city TEXT, last_donation TEXT
);
CREATE TABLE request_blood (
    id SERIAL PRIMARY KEY, hospital_name TEXT, contact_person TEXT,
    contact TEXT, email TEXT, blood_group TEXT, units TEXT,
    required_date TEXT, purpose TEXT
);
```

Update the credentials in `app/app.py` (`psycopg2.connect(...)`) to match
your local Postgres setup, then run the app:

```bash
python app/app.py
```

In a second terminal, run the Selenium suite:

```bash
pytest tests/test_ui_selenium.py -v --html=report_ui.html --self-contained-html
```

Requires Chrome + a matching `chromedriver` on your `PATH`.

## Notes for interviews / portfolio use

- The app under test had **no `requirements.txt`** in the original repo —
  one was created here based on the imports in `app.py`.
- Some tests intentionally assert the *current buggy* behavior (documented
  clearly in comments/docstrings) rather than silently skipping it, so the
  suite doubles as living documentation of known issues until they're fixed.
- This suite deliberately mixes **manual test case design**, **API/route
  testing**, and **UI automation** — the three layers a QA role typically
  expects, rather than just one.
