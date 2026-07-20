# Test Plan — Hospitally (Emergency Blood Donation Platform)

## 1. Objective
Verify the core functionality, data integrity, and security of the Hospitally
Flask application: donor registration, blood request submission, and admin
login/dashboard access.

## 2. Application Under Test
- **Repo:** github.com/Punith2412/HOSPITALLY
- **Stack:** Flask, PostgreSQL, Flask-JWT-Extended
- **Routes tested:** `/`, `/blood`, `/doner`, `/request_blood`, `/login`, `/dashboard`

## 3. Scope

**In scope:**
- Donor registration form (`/doner`) — field validation, DB insert, redirect behavior
- Blood request form (`/request_blood`) — field validation, DB insert, redirect behavior
- Admin login (`/login`) — valid/invalid credentials, JWT token issuance
- Dashboard access control (`/dashboard`) — authentication enforcement
- Static/info pages (`/`, `/blood`) — basic load/render checks

**Out of scope:**
- Load/performance testing
- Cross-browser compatibility (tested on Chrome only)
- Email/SMS notification testing (not implemented in app)

## 4. Test Approach
- **Manual testing** — functional, negative, and boundary test cases executed
  against forms and routes, logged in `test_cases.xlsx`
- **Automated testing** — Selenium (UI flows) + PyTest with Flask test client
  (route-level/API checks), in `tests/`
- **Bug tracking** — defects logged in `bug_report.xlsx` with severity and
  reproduction steps

## 5. Test Environment
- Local Flask dev server (`app.run(debug=True)`)
- PostgreSQL database (`hemotrix`)
- Chrome + ChromeDriver for Selenium
- Python 3.11, pytest, selenium

## 6. Entry / Exit Criteria
- **Entry:** App runs locally without startup errors, DB is reachable
- **Exit:** All planned test cases executed; all found defects logged with
  severity; critical/high severity defects reported back to dev

## 7. Known Constraints
- No `requirements.txt` existed in the original repo — created one for this
  test suite based on the imports in `app.py`
- No test/staging DB was provided — tests assume a local Postgres instance
  seeded per the setup steps in `README.md`
