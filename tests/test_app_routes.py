"""
Route-level / API tests for the Hospitally Flask app.

These use Flask's built-in test client, so no browser is needed to run
this file. The DB layer (psycopg2 cursor/connection) is mocked with
unittest.mock so these tests run WITHOUT a live Postgres instance -
useful for quick CI-style checks. For full end-to-end behavior
(actual DB writes), run against a real local Postgres instance instead
(see README.md) and use tests/test_ui_selenium.py.

Run with:
    pytest tests/test_app_routes.py -v --html=report.html --self-contained-html
"""

import sys
import os
from unittest.mock import MagicMock, patch
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))


@pytest.fixture
def client():
    """Spin up the Flask app with a mocked DB connection/cursor."""
    with patch("psycopg2.connect") as mock_connect:
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        import app as flask_app_module
        flask_app_module.app.config["TESTING"] = True
        flask_app_module.cur = mock_cursor
        flask_app_module.conn = mock_conn

        with flask_app_module.app.test_client() as client:
            yield client, mock_cursor, mock_conn


# ---------------------------------------------------------------------
# Static / info pages
# ---------------------------------------------------------------------

def test_home_page_loads(client):
    c, _, _ = client
    resp = c.get("/")
    assert resp.status_code == 200


def test_blood_info_page_loads(client):
    c, _, _ = client
    resp = c.get("/blood")
    assert resp.status_code == 200


# ---------------------------------------------------------------------
# Donor form (/doner) - TC_001-TC_008, TC_023, TC_026
# ---------------------------------------------------------------------

def test_doner_get_shows_form(client):
    c, _, _ = client
    resp = c.get("/doner")
    assert resp.status_code == 200


def test_doner_valid_submission_inserts_and_commits(client):
    c, cur, conn = client
    resp = c.post("/doner", data={
        "name": "Ravi Kumar", "age": "25", "gender": "Male",
        "blood_group": "O+", "phone": "9876543210",
        "email": "ravi@test.com", "city": "Bengaluru",
        "last_donation": "2025-01-01",
    })
    assert cur.execute.called, "Expected an INSERT to be executed"
    assert conn.commit.called, "Expected conn.commit() to be called"
    # BUG_003: redirect("/") is called without `return` in app.py, so the
    # response is actually the re-rendered form (200), NOT a redirect (302).
    # This assertion documents the *current* (buggy) behavior.
    assert resp.status_code == 200, (
        "Known bug (BUG_003): missing `return` before redirect('/') in "
        "the /doner POST handler means no redirect happens."
    )


@pytest.mark.xfail(reason="BUG_004: missing 'name' field causes a raw 400/KeyError instead of a friendly validation message. Documents a known bug until input validation is added to app.py.")
def test_doner_missing_required_field_should_not_crash(client):
    """TC_002 - currently FAILS: app raises an unhandled KeyError (400)."""
    c, cur, conn = client
    resp = c.post("/doner", data={
        "age": "25", "gender": "Male", "blood_group": "O+",
        "phone": "9876543210", "email": "ravi@test.com",
        "city": "Bengaluru", "last_donation": "2025-01-01",
        # 'name' intentionally omitted
    })
    # Document known bug: no graceful validation exists yet.
    assert resp.status_code in (200, 302), (
        "BUG_004: missing 'name' field causes a raw 400/KeyError instead "
        "of a friendly validation message. This test is expected to FAIL "
        "until input validation is added to app.py."
    )


def test_doner_negative_age_currently_accepted(client):
    """TC_003 - documents BUG_005: no server-side validation on age."""
    c, cur, conn = client
    c.post("/doner", data={
        "name": "Test User", "age": "-5", "gender": "Male",
        "blood_group": "O+", "phone": "9876543210",
        "email": "test@test.com", "city": "Bengaluru",
        "last_donation": "2025-01-01",
    })
    inserted_args = cur.execute.call_args[0][1]
    assert "-5" in inserted_args, "Confirms negative age currently reaches the DB insert (bug)"


# ---------------------------------------------------------------------
# Blood request form (/request_blood) - TC_009-TC_013, TC_024, TC_027
# ---------------------------------------------------------------------

def test_request_blood_get_shows_form(client):
    c, _, _ = client
    resp = c.get("/request_blood")
    assert resp.status_code == 200


def test_request_blood_valid_submission_redirects(client):
    c, cur, conn = client
    resp = c.post("/request_blood", data={
        "hospital_name": "City Hospital", "contact_person": "Dr. Rao",
        "contact_number": "9988776655", "email": "hospital@test.com",
        "blood_group": "A+", "units": "2",
        "required_date": "2026-08-01", "purpose": "Surgery",
    }, follow_redirects=False)
    assert cur.execute.called
    assert conn.commit.called
    assert resp.status_code == 302, "This route DOES redirect correctly (unlike /doner)"


def test_request_blood_negative_units_currently_accepted(client):
    """TC_011 - documents BUG_005."""
    c, cur, conn = client
    c.post("/request_blood", data={
        "hospital_name": "City Hospital", "contact_person": "Dr. Rao",
        "contact_number": "9988776655", "email": "hospital@test.com",
        "blood_group": "A+", "units": "-3",
        "required_date": "2026-08-01", "purpose": "Surgery",
    })
    inserted_args = cur.execute.call_args[0][1]
    assert "-3" in inserted_args, "Confirms negative units currently reach the DB insert (bug)"


# ---------------------------------------------------------------------
# Login (/login) - TC_014-TC_018
# ---------------------------------------------------------------------

def test_login_valid_credentials_returns_token(client):
    c, _, _ = client
    resp = c.post("/login", json={"username": "admin", "password": "1234"})
    assert resp.status_code == 200
    assert "access_token" in resp.get_json()


def test_login_invalid_password_returns_401(client):
    c, _, _ = client
    resp = c.post("/login", json={"username": "admin", "password": "wrongpass"})
    assert resp.status_code == 401
    assert resp.get_json()["message"] == "Invalid credentials"


def test_login_sql_injection_attempt_fails_safely(client):
    """TC_017 - confirms this is SAFE since it's a plain string comparison,
    not a raw SQL query built from user input."""
    c, _, _ = client
    resp = c.post("/login", json={
        "username": "admin' OR '1'='1", "password": "anything"
    })
    assert resp.status_code == 401


def test_login_empty_credentials_returns_401(client):
    c, _, _ = client
    resp = c.post("/login", json={"username": "", "password": ""})
    assert resp.status_code == 401


# ---------------------------------------------------------------------
# Dashboard access control - TC_019, TC_020 (BUG_001, CRITICAL)
# ---------------------------------------------------------------------

def test_dashboard_accessible_without_login_documents_critical_bug(client):
    """
    TC_019 / BUG_001 - CRITICAL.
    Expected: 401/403/redirect when not authenticated.
    Actual (current app.py): 200, no auth check exists at all on /dashboard.
    This test intentionally asserts the *current buggy* behavior so it
    passes today and starts FAILING the moment someone fixes the bug -
    at which point this test should be updated to assert 401/302 instead.
    """
    c, _, _ = client
    resp = c.get("/dashboard")
    assert resp.status_code == 200, (
        "CRITICAL BUG_001: /dashboard has no authentication check. "
        "Anyone can access it directly without logging in."
    )
