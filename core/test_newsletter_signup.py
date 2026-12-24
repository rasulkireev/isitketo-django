import json

import pytest
import requests
import structlog
from django.template.loader import render_to_string
from django.test import Client

from core import views

ADDRESS = "reader@example.com"
# Buttondown's documented input: https://docs.buttondown.com/api-subscribers-create
DOCUMENTED_FIELDS = {
    "email_address", "notes", "metadata", "tags", "referrer_url", "utm_campaign", "utm_medium", "utm_source",
    "referring_subscriber_id", "type", "ip_address",
}  # fmt: skip


def buttondown(monkeypatch, status, body):
    """Answer like Buttondown, which rejects any field it does not know with a 422."""
    calls = []

    def post(url, headers, json, timeout):
        calls.append({"url": url, "headers": headers, "json": json})
        unknown = sorted(set(json) - DOCUMENTED_FIELDS)
        response = requests.Response()
        response.status_code = 422 if unknown else status
        errors = [{"type": "extra_forbidden", "loc": ["body", "payload", field]} for field in unknown]
        response._content = _encode({"detail": errors} if unknown else body)
        return response

    monkeypatch.setattr(views.requests, "post", post)
    return calls


def _encode(body):
    return body if isinstance(body, bytes) else json.dumps(body).encode()


def sign_up(client, email=ADDRESS):
    return client.post("/newsletter-signup/", {"email": email}, headers={"referer": "https://isitketo.org/guava"})


def test_signup_sends_only_fields_that_buttondown_accepts(client, monkeypatch):
    calls = buttondown(monkeypatch, 201, {"id": "sub_1"})
    assert sign_up(client).json() == {"success": True, "message": views.SIGNUP_ACCEPTED}
    assert calls[0]["url"] == "https://api.buttondown.com/v1/subscribers"
    assert calls[0]["headers"]["X-API-Version"] == "2026-11-10"
    assert calls[0]["json"] == {
        "email_address": ADDRESS,
        "referrer_url": "https://isitketo.org/guava",
        "type": "unactivated",
    }


@pytest.mark.parametrize("code", ["email_already_exists", "subscriber_already_exists"])
def test_known_address_gets_the_same_answer_as_a_new_one(client, monkeypatch, code):
    buttondown(monkeypatch, 400, {"code": code, "detail": "Already here."})
    assert sign_up(client).json() == {"success": True, "message": views.SIGNUP_ACCEPTED}


@pytest.mark.parametrize(
    ("status", "body"),
    [
        (400, {"code": "email_invalid", "detail": "Not valid."}),
        (422, {"detail": [{"type": "string_pattern_mismatch", "loc": ["body", "payload", "email_address"]}]}),
    ],
)
def test_bad_address_asks_the_reader_to_check_it(client, monkeypatch, status, body):
    buttondown(monkeypatch, status, body)
    assert sign_up(client).json() == {"success": False, "message": views.SIGNUP_REJECTED}


@pytest.mark.parametrize(
    ("status", "body"),
    [
        (400, {"code": "newsletter_not_accepting_subscribers", "detail": "Closed."}),
        (422, {"detail": [{"type": "extra_forbidden", "loc": ["body", "payload", "subscriber_type"]}]}),
        (422, {"detail": "Unexpected text"}),
        (500, b"<html>"),
        (502, ["not", "an", "object"]),
    ],
)
def test_other_failures_are_logged_without_the_address(client, monkeypatch, status, body):
    buttondown(monkeypatch, status, body)
    with structlog.testing.capture_logs() as logs:
        monkeypatch.setattr(views, "logger", structlog.get_logger("test"))
        response = sign_up(client)
    assert response.json() == {"success": False, "message": views.SIGNUP_FAILED}
    assert [log["log_level"] for log in logs] == ["error"]
    assert ADDRESS not in str(logs)


def test_network_failure_is_reported_to_the_reader(client, monkeypatch):
    def post(*args, **kwargs):
        raise requests.ConnectTimeout("timed out")

    monkeypatch.setattr(views.requests, "post", post)
    assert sign_up(client).json() == {"success": False, "message": views.SIGNUP_FAILED}


def test_empty_address_never_reaches_buttondown(client, monkeypatch):
    calls = buttondown(monkeypatch, 201, {"id": "sub_1"})
    assert sign_up(client, "  ").json()["success"] is False
    assert calls == []


def test_opening_the_signup_address_is_not_a_server_error():
    assert Client().get("/newsletter-signup/").status_code == 405


def test_form_never_puts_the_address_in_the_page_url(rf):
    html = render_to_string("components/newsletter.html", request=rf.get("/"))
    assert '<form method="post" action="/newsletter-signup/"' in html
