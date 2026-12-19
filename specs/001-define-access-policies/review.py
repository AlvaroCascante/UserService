"""Offline checks and blind client walkthroughs for the synthetic card 004 contract."""
import argparse
import csv
import sys
import json
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parent / "contracts"
APP = "X-Application-Name"
GROUPS = [f"T{i:02d}" for i in range(1, 13)]
doc = json.loads((ROOT / "examples.json").read_text())
cases = {c["id"]: c for c in doc["cases"]}


def request(key):
    return cases[key]["request"]


def reply(key):
    return cases[key]["response"]


def outcome(key):
    body = reply(key)["body"] or {}
    return body.get("outcome") or body.get("data", {}).get("outcome")


def expect(key, status, result=None):
    assert (reply(key)["status"], outcome(key)) == (status, result), key


def token_fields(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("accessToken", "refreshToken"):
                yield k
            yield from token_fields(v)
    if isinstance(obj, list):
        for v in obj:
            yield from token_fields(v)


def structure():
    review = (ROOT / "review.md").read_text()
    original = review.split("```text\n", 1)[1].split("```", 1)[0].splitlines()
    assert len(original) == len(set(original)) == 199
    assert not set(original) - cases.keys(), set(original) - cases.keys()
    assert len(cases) == len(doc["cases"]), "Duplicate case ID"
    assert {key.split("-")[0] for key in cases} == set(GROUPS)
    for key, c in cases.items():
        assert re.fullmatch(r"T\d\d-[\w-]+", key), key
        assert all(c[k] for k in ("start", "action", "effect")), key
        req, res = request(key), reply(key)
        assert {"method", "path", "headers", "body"} <= req.keys(), key
        assert req["path"].startswith("/") and req["method"] in ("GET", "POST", "DELETE"), key
        body, status = res["body"] or {}, res["status"]
        assert c["issued"] in ("none", "pair"), key
        tokens = sorted(token_fields(body))
        if c["issued"] == "pair":
            assert req["path"] not in ("/api/auth/logout", "/api/auth/invitations/accept"), key
            assert tokens == ["accessToken", "refreshToken"] and not outcome(key), key
            assert status in (200, 201) and req["headers"][APP], key
            pair = body["data"]["registration"]["tokenResponse"] if status == 201 else body
            assert pair["accessToken"] and pair["refreshToken"], key
            assert type(pair["expiresIn"]) is int and pair["expiresIn"] > 0, key
        else:
            assert not tokens, key
        if status is None:
            assert key == "T11-uncertain" and res["transport"] == "TIMEOUT" and not tokens
            continue
        if status >= 400:
            assert body["data"]["outcome"] and body["errorCode"] == status, key
        elif status != 204 and c["issued"] == "none":
            assert outcome(key), key
        if status == 204:
            assert res["body"] is None, key
        if status == 429:
            assert int(res["headers"]["Retry-After"]) > 0, key
        if status == 404 or outcome(key) == "PROFILE_REQUIRED":
            assert key.startswith("T01-") and status == 404 and outcome(key) == "PROFILE_REQUIRED", key


def audit_contract():
    access = (ROOT / "access.md").read_text()
    migration = (ROOT / "migration.md").read_text()
    assert all(doc["version"] in s for s in (access, migration, (ROOT / "review.md").read_text()))
    errors = {}
    for statuses, names in re.findall(r"^\| ([45]\d\d(?: or \d+)?) \| ([A-Z_, ]+) \|", access, re.M):
        for name in names.split(", "):
            errors[name] = {int(n) for n in statuses.split(" or ")}
    observed = {outcome(k) for k in cases} - {None}
    successes = {"APPLICATION_CREATED", "INVITED", "ACTIVATED", "MFA_REQUIRED",
                 "APPLICATION_SELECTION_REQUIRED", "ACTION_VERIFIED", "ACTIVATION_REQUIRED",
                 "RESET_REQUIRED"}
    assert observed == errors.keys() | successes, observed ^ (errors.keys() | successes)
    routes = {}
    for key in cases:
        req = request(key)
        headers = req["headers"]
        if req["body"] is not None:
            assert headers["Content-Type"] == "application/json", key
        status = reply(key)["status"]
        if status is None:
            continue
        path = re.sub(r"/applications/[^/]+/", "/applications/{app}/", req["path"])
        path = re.sub(r"/(admins|technicians|invitations)/[ami]\d+", r"/\1/{id}", path)
        routes.setdefault((req["method"], path), set()).add(status < 400)
        if status >= 400:
            continue
        assert headers.get(APP), key
        if path.startswith("/api/applications"):
            assert headers["Authorization"].startswith("Bearer "), key
            if outcome(key) != "MFA_REQUIRED":
                assert headers["X-Action-Proof"], key
        if path in ("/api/auth/login", "/api/auth/admin/login"):
            assert headers["Authorization"].startswith("Basic ") and req["body"] is None, key
        if path in ("/api/auth/refresh", "/api/auth/logout", "/api/auth/admin/select"):
            assert headers["Authorization"].startswith("Bearer ") and req["body"] is None, key
        if path in ("/api/auth/firebase-login", "/api/auth/firebase-registration"):
            assert headers["Authorization"].startswith("Bearer ") and headers[APP] == "PEDPAL", key
    for route, decisions in routes.items():
        assert decisions == {True, False}, route
    for result in observed:
        assert result in access, result
    for key in cases:
        status = reply(key)["status"]
        if status and status >= 400:
            assert status in errors[outcome(key)], key
        if outcome(key) == "MFA_REQUIRED":
            b = reply(key)["body"]
            assert b["challengeId"] and b["expiresIn"] > 0
            assert b["nextStep"] in ("VERIFY", "VERIFY_ACTION", "ENROLL", "CONFIRM")
    for raw in re.findall(r"```json\n(.*?)\n```", access + migration, re.S):
        sample = json.loads(raw)
        assert any(reply(key)["body"] == sample for key in cases), sample
    for raw in re.findall(r"`(\{\x22outcome\x22:.*?\})`", access):
        assert json.loads(raw) in [reply(k)["body"] for k in cases]
    for key in ("T12-body-only", "T12-corrected"):
        req = request(key)
        wire = [req["method"] + " " + req["path"]]
        wire.extend(f"{name}: {value}" for name, value in req["headers"].items())
        if req["body"]:
            wire.extend(["", json.dumps(req["body"], separators=(",", ":"))])
        assert "\n".join(wire) in migration, key


def check_synthetic(obj):
    if isinstance(obj, list):
        for value in obj:
            check_synthetic(value)
    elif isinstance(obj, dict):
        for name, value in obj.items():
            if name == "Authorization":
                assert re.fullmatch(r"(Basic|Bearer) demo-[\w-]+", value)
            if name in {"proof", "newPassword", "backupCode", "resetProof", "identityProof",
                        "accessToken", "refreshToken", "selectionRef", "challengeId", "invitation",
                        "setup", "actionProof", "X-Action-Proof"}:
                assert value.startswith("demo-"), name
            if name == "recoveryCodes":
                assert all(code.startswith("demo-") for code in value)
            if name == "userId":
                assert value == "00000000-0000-4000-8000-000000000004"
            if name == "idNumber":
                assert value.startswith("SYN-")
            check_synthetic(value)
    elif isinstance(obj, str):
        assert all(domain == "example.invalid" for domain in re.findall(r"@([\w.-]+)", obj))
        assert not re.search(r"-----BEGIN|eyJ[\w-]+\.[\w-]+\.", obj)


def masked(value):
    if isinstance(value, dict):
        return {k: masked(v) for k, v in value.items() if k != "message"}
    if isinstance(value, list):
        return [masked(v) for v in value]
    return value


def packet(selected, client, show_key):
    # Number against the entire version so a filtered worksheet retains its references.
    numbers = {key: f"C{i:03}" for i, key in enumerate(cases, 1)}
    writer = csv.writer(sys.stdout) if client else None
    if writer:
        writer.writerow(["Version", "Client", "Case", "Start", "Received at", "Request",
                         "Response", "Reviewer", "Action", "Credentials", "State change",
                         "Evidence or exclusion reason", "Discrepancy"])
    for key in selected:
        if show_key:
            print(numbers[key], key)
            continue
        start = re.sub(r"T\d\d-[\w-]+", lambda m: numbers[m[0]], cases[key]["start"])
        row = dict(version=doc["version"], id=numbers[key], start=start,
                   request=request(key), response=masked(reply(key)))
        if "receivedAt" in cases[key]:
            row["receivedAt"] = cases[key]["receivedAt"]
        if writer:
            writer.writerow([row["version"], client, row["id"], start, row.get("receivedAt", ""),
                             json.dumps(row["request"]), json.dumps(row["response"])] + [""] * 6)
        else:
            print(json.dumps(row))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--blind", action="store_true", help="Print only the reviewer inputs")
    mode.add_argument("--worksheet", choices=["PedalPal", "PedalPalStore"], help="Blind CSV on stdout")
    mode.add_argument("--key", action="store_true", help="Organizer only, map numbers to case IDs")
    parser.add_argument("groups", nargs="*", help="T01 through T12, default all")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable Python assertions")
    groups = set(args.groups or GROUPS)
    if not groups <= set(GROUPS):
        parser.error("Expected scenario groups T01 through T12")
    structure()
    audit_contract()
    check_synthetic(doc)
    selected = [k for k in cases if k[:3] in groups]
    if args.blind or args.worksheet or args.key:
        packet(selected, args.worksheet, args.key)
        return
    for applicable, check in CHECKS:
        if groups.intersection(applicable):
            check()
    counts = Counter(k[:3] for k in selected)
    print(" ".join(f"{k}={counts[k]}" for k in sorted(counts)))
    print(f'{doc["version"]} · {len(selected)} cases checked · 199 baseline IDs retained')


def customer_reply(key):
    expect(key, 201)
    body = reply(key)["body"]
    assert body["errorCode"] == 0
    registration = body["data"]["registration"]
    assert set(registration) == {"user", "tokenResponse"}
    user = registration["user"]
    assert UUID(user["userId"]) and user["applicationCode"] == "PEDPAL"
    assert all(isinstance(user[k], str) for k in
               ("idNumber", "name", "lastname", "username", "nickname", "applicationName"))
    return registration


def customers():
    for provider in ("google", "password"):
        prefix = "T01-" + provider + "-"
        expect(prefix + "new", 404, "PROFILE_REQUIRED")
        assert cases[prefix + "new"]["action"] == "Complete Profile"
        for step in ("new", "complete", "repeat", "return"):
            req = request(prefix + step)
            login = step in ("new", "return")
            assert req["method"] == ("GET" if login else "POST")
            assert req["path"] == "/api/auth/firebase-" + ("login" if login else "registration")
            assert req["headers"][APP] == "PEDPAL"
        created = customer_reply(prefix + "complete")
        assert customer_reply(prefix + "return")["user"] == created["user"]
        expect(prefix + "repeat", 409, "ALREADY_REGISTERED")
        assert cases[prefix + "repeat"]["effect"] == "No change"
    for reason in ("invalid", "expired", "revoked", "wrong-project", "disabled", "unverified"):
        for route in ("login", "register"):
            key = f"T02-{reason}-{route}"
            if reason in ("disabled", "unverified"):
                expect(key, 403, "ACCESS_DENIED")
            else:
                expect(key, 401, "INVALID_CREDENTIALS")
    for route in ("login", "register", "refresh", "select"):
        for error in ("missing", "blank"):
            expect(f"T03-{error}-{route}", 400, "INVALID_INPUT")
        for error in ("unknown", "inactive", "no-sign-in-policy", "no-enrollment-policy"):
            expect(f"T03-{error}-{route}", 403, "ACCESS_DENIED")
    for key in cases:
        if key.startswith(("T03-local", "T03-USERSERVIC", "T03-PEDSTORE")):
            expect(key, 403, "ACCESS_DENIED")
        if key.startswith(("T02-", "T03-")):
            assert cases[key]["action"] != "Complete Profile" and cases[key]["issued"] == "none"
    assert "nickname" not in request("T01-no-nickname")["body"]
    assert customer_reply("T01-no-nickname")["user"]["nickname"] == ""
    for field in ("idNumber", "name", "lastname"):
        key = "T01-missing-" + field
        assert field not in request(key)["body"]["person"]
        expect(key, 400, "INVALID_INPUT")
    for state in ("suspended", "revoked"):
        for suffix in ("membership", "register-membership"):
            expect(f"T02-{state}-{suffix}", 403, "ACCESS_DENIED")
    for route in ("register", "login"):
        expect("T02-verifier-" + route, 503, "TEMPORARY_FAILURE")
        expect("T02-conflict-" + route, 403, "ACCESS_DENIED")


def grants():
    for key in ("T04-create", "T04-customer-app", "T04-code-min", "T04-code-max"):
        expect(key, 201, "APPLICATION_CREATED")
        assert reply(key)["body"]["adminInvitation"] == "PENDING"
        assert request(key)["body"]["code"] == reply(key)["body"]["code"]
        assert "ADMIN" in reply(key)["body"]["roles"]
    assert len(request("T04-code-min")["body"]["code"]) == 1
    assert len(request("T04-code-max")["body"]["code"]) == 10
    for key in ("email", "policy", "missing-enrollment", "code-blank", "code-long"):
        expect("T04-" + key, 400, "INVALID_INPUT")
    expect("T04-duplicate", 409, "CODE_IN_USE")
    expect("T04-duplicate-name", 409, "NAME_IN_USE")
    for key in cases:
        if request(key)["path"] == "/api/applications" and reply(key)["status"] >= 400:
            assert cases[key]["effect"].startswith("No partial"), key
        if key.startswith("T04-last-") or key == "T04-race":
            expect(key, 409, "LAST_ADMIN")
    for suffix in ("unauthorized", "deny-removal", "grant-ADMIN", "grant-SYSTEM", "technician", "cross"):
        expect("T04-" + suffix, 403, "ACCESS_DENIED")
    for key in ("T04-appoint", "T04-invite", "T05-delivery-failed", "T08-reinvite"):
        expect(key, 201, "INVITED")
    for key in ("T05-resend", "T05-delivery-retry"):
        expect(key, 200, "INVITED")
    expect("T05-cancel", 204)
    for suffix in ("expired", "used", "cancelled", "superseded", "wrong-app", "concurrent-loser", "at-expiry"):
        expect("T05-" + suffix, 410, "LINK_INVALID")
    for key in ("T05-resend", "T05-cancel", "T08-reinvite", "T08-link"):
        expect(key + "-denied", 403, "ACCESS_DENIED")
    for key in ("T08-suspend", "T08-reinstate", "T08-revoke"):
        expect(key, 204)
        expect(key + "-denied", 403, "ACCESS_DENIED")
    assert cases["T08-firebase"]["issued"] == cases["T08-tech"]["issued"] == "pair"
    assert request("T05-admin-successor")["headers"][APP] == request("T05-new")["headers"][APP]
    for key in ("T05-before-expiry", "T08-rejoin"):
        expect(key, 200, "ACTIVATED")
        assert reply(key)["body"]["nextStep"] == "STAFF_SIGN_IN"
    assert cases["T04-remove"]["request"] == cases["T04-retain-technician"]["request"]
    assert reply("T04-remove") == reply("T04-retain-technician") == {"status": 204, "body": None}
    assert "no technician grant created" in cases["T04-remove"]["effect"]
    assert "Independent TECHNICIAN grant remains active" in cases["T04-retain-technician"]["effect"]
    assert reply("T04-accepted-before-mfa")["status"] == 204
    assert cases["T05-admin-successor"]["issued"] == "none"
    for key in ["T05-admin", "T05-admin-successor", "T05-new", "T05-existing", "T08-link"]:
        step = "ADMIN_SIGN_IN" if key.startswith("T05-admin") else "STAFF_SIGN_IN"
        assert reply(key)["body"] == {"outcome": "ACTIVATED", "nextStep": step}
        assert cases[key]["issued"] == "none"
    assert reply("T04-last-pending")["status"] == reply("T04-race")["status"] == 409
    assert reply("T05-new")["status"] == 200 and reply("T05-concurrent-loser")["status"] == 410


def verification():
    for role in ("admin", "system", "required-tech", "opted-in-tech"):
        for step in (["VERIFY"] if role == "opted-in-tech" else ["ENROLL", "VERIFY"]):
            key = f"T06-{role}-{step}"
            expect(key, 200, "MFA_REQUIRED")
            assert reply(key)["body"]["nextStep"] == step
            assert request(key)["path"] == "/api/auth/" + ("admin/login" if role == "admin" else "login")
    expect("T06-enroll", 200, "MFA_REQUIRED")
    assert reply("T06-enroll")["body"]["nextStep"] == "CONFIRM"
    for key in ("T06-confirm", "T06-verified", "T06-before-expiry"):
        expect(key, 200, "APPLICATION_SELECTION_REQUIRED")
        assert reply(key)["body"]["expiresIn"] == 900
    for key in ("T06-optional", "T06-confirm-technician", "T06-verified-SYSTEM",
                "T06-verified-TECHNICIAN", "T06-select", "T06-switch", "T06-last-switch"):
        assert cases[key]["issued"] == "pair"
    for suffix in ("invalid", "expired", "replayed", "wrong-subject", "wrong-purpose",
                   "wrong-app", "at-expiry", "enroll-denied", "confirm-denied", "action-denied"):
        expect("T06-" + suffix, 401, "CHALLENGE_INVALID")
    for suffix in ("revoked-during-check", "no-eligible-apps", "revoked-choice", "no-mfa-admin"):
        expect("T06-" + suffix, 403, "ACCESS_DENIED")
    expect("T06-promoted", 403, "REAUTH_REQUIRED")
    expect("T06-action", 200, "ACTION_VERIFIED")
    expect("T06-limit-across", 429, "RATE_LIMITED")
    expect("T06-consumed-action", 200, "MFA_REQUIRED")
    assert reply("T06-consumed-action")["body"]["nextStep"] == "VERIFY_ACTION"
    expect("T06-deadline", 401, "REAUTH_REQUIRED")
    assert request("T06-deadline") == request("T06-last-switch")
    for state in ("inactive", "blocked", "absent", "suspended", "revoked", "roleless"):
        for path in ("login", "refresh"):
            expect(f"T07-{state}-{path}", 403, "ACCESS_DENIED")
    expect("T07-pending", 200, "ACTIVATION_REQUIRED")
    assert reply("T07-unknown-user") == reply("T07-wrong-password")
    assert reply("T06-verified")["body"]["applications"] == ["PEDPAL", "PEDSTORE"]
    assert cases["T06-verified"]["issued"] == "none"
    assert reply("T06-select")["body"]["accessToken"] != reply("T06-switch")["body"]["accessToken"]
    for target, other in [("STOREA", "STOREB"), ("STOREB", "STOREA")]:
        own = cases[f"T06-scope-{target}-{target}"]
        cross = cases[f"T06-scope-{other}-{target}"]
        assert own["response"]["status"] == 201
        assert cross["response"]["status"] == 403 and cross["effect"] == "No change"
        assert cross["response"]["body"]["data"]["outcome"] == "ACCESS_DENIED"
        for case, source in [(own, target), (cross, other)]:
            headers = case["request"]["headers"]
            assert headers["Authorization"] == "Bearer demo-admin-" + source
            assert headers["X-Application-Name"] == target
        expected = dict(own["request"], headers=dict(own["request"]["headers"],
                        Authorization=cross["request"]["headers"]["Authorization"]))
        assert expected == cross["request"]
    assert reply("T06-revoked-choice")["status"] == 403
    assert reply("T06-expired-selector")["status"] == 401


def compatibility():
    received = datetime(2026, 12, 19, 10, tzinfo=timezone.utc)
    legacy = doc["legacyAndroidExpectation"]
    assert legacy["tokenPath"] == "data.registration.tokenResponse"
    assert legacy["expiryInterpretation"] == "Absolute timestamp"
    assert "tokenResponse" in legacy["example"]["data"]["registration"]
    old, corrected = request("T12-body-only"), request("T12-corrected")
    expect("T12-body-only", 401, "INVALID_CREDENTIALS")
    expect("T03-missing-refresh", 400, "INVALID_INPUT")
    expect("T12-corrected", 200)
    for req in (old, corrected, request("T03-missing-refresh")):
        assert req["method"] == "POST" and req["path"] == "/api/auth/refresh"
    assert APP not in old["headers"] and "Authorization" not in old["headers"]
    bearer = "Bearer " + old["body"]["refreshToken"]
    assert corrected["headers"] == {APP: "PEDPAL", "Authorization": bearer}
    assert corrected["body"] is None
    assert request("T03-missing-refresh") == dict(corrected, headers={"Authorization": bearer})
    renewed = reply("T12-corrected")["body"]
    assert set(renewed) == {"accessToken", "refreshToken", "expiresIn"}
    for key in ("T12-login", "T12-registration", "T12-corrected"):
        pair = renewed if key == "T12-corrected" else customer_reply(key)["tokenResponse"]
        assert cases[key]["receivedAt"] == received.isoformat()
        expires = received + timedelta(seconds=pair["expiresIn"])
        assert expires == received.replace(hour=11)
        assert expires.isoformat() == cases[key]["expiresAt"]


def sessions():
    assert reply("T09-known") == reply("T09-unknown") == reply("T09-firebase-only")
    expect("T09-known", 204)
    expect("T09-reset-required", 200, "RESET_REQUIRED")
    for key in ("T09-confirm", "T09-success", "T09-before-expiry"):
        expect(key, 204)
        assert "prior local sessions" in cases[key]["effect"]
    for suffix in ("at-expiry", "expired", "reused", "wrong-user"):
        expect("T09-" + suffix, 410, "LINK_INVALID")
    expect("T09-limit", 429, "RATE_LIMITED")
    expect("T09-backup", 200, "MFA_REQUIRED")
    assert reply("T09-backup")["body"]["nextStep"] == "ENROLL"
    for key in ("T09-backup-invalid", "T09-backup-spent"):
        expect(key, 401, "CHALLENGE_INVALID")
    assert request("T09-backup") == request("T09-backup-spent")
    expect("T10-reduced", 200)
    assert cases["T10-reduced"]["issued"] == "pair"
    assert "Retain ADMIN only" in cases["T10-reduced"]["effect"]
    expect("T10-last-role", 403, "ACCESS_DENIED")
    for suffix in ("malformed", "access-token", "selector"):
        expect("T10-" + suffix, 401, "INVALID_CREDENTIALS")
    for suffix in ("wrong-app", "logout-denied"):
        expect("T10-" + suffix, 403, "ACCESS_DENIED")
    for suffix in ("expired", "after-logout"):
        expect("T10-" + suffix, 401, "SESSION_EXPIRED")
    for key in ("T11-outage", "T11-renew-outage"):
        expect(key, 503, "TEMPORARY_FAILURE")
        assert "retry" in cases[key]["action"] and cases[key]["effect"] == "No change"
    expect("T11-expired", 401, "SESSION_EXPIRED")
    assert reply("T11-uncertain") == {"status": None, "body": None, "transport": "TIMEOUT"}
    assert "Do not retry" in cases["T11-uncertain"]["action"]
    # Replay both arrival orders. A terminal decision always discards a late success.
    for order in (("T10-winner", "T10-concurrent-loser"), ("T10-concurrent-loser", "T10-winner")):
        closed, stored = False, None
        for key in order:
            result = masked(reply(key))
            if result["body"].get("data", {}).get("outcome") == "SESSION_EXPIRED":
                closed, stored = True, None
            elif not closed:
                stored = result["body"]
        assert closed and stored is None
    assert sum(cases[k]["issued"] == "pair" for k in ["T10-winner", "T10-concurrent-loser"]) == 1
    for key in ["T10-concurrent-loser", "T10-replay"]:
        assert cases[key]["request"] == cases["T10-winner"]["request"]
        assert reply(key)["status"] == 401
        assert reply(key)["body"]["data"]["outcome"] == "SESSION_EXPIRED"
    winner = reply("T10-winner")["body"]
    for kind in ["access", "refresh"]:
        c = cases["T10-reject-successor-" + kind]
        assert c["request"]["headers"]["Authorization"] == "Bearer " + winner[kind + "Token"]
        assert c["response"]["status"] == 401 and c["issued"] == "none"
        assert c["response"]["body"]["data"]["outcome"] == "SESSION_EXPIRED"
    assert reply("T10-logout-first") == reply("T10-logout-repeat")
    logout = cases["T10-admin-logout"]["request"]
    assert logout == cases["T10-admin-logout-repeat"]["request"]
    assert logout["path"] == "/api/auth/logout"
    assert reply("T10-admin-logout") == reply("T10-admin-logout-repeat") == {"status": 204, "body": None}
    assert cases["T10-admin-closed"]["request"]["headers"] == logout["headers"]
    assert reply("T10-admin-closed")["status"] == 401
    assert reply("T10-admin-closed")["body"]["data"]["outcome"] == "SESSION_EXPIRED"
    for app, source, renewal in [("PEDPAL", "T06-select", "T10-renew-other-app"),
                                 ("PEDSTORE", "T06-switch", "T10-admin-closed")]:
        retry = "T10-reselect-" + app
        assert cases[retry]["request"] == cases[source]["request"]
        assert reply(retry)["status"] == 401
        assert reply(retry)["body"]["data"]["outcome"] == "REAUTH_REQUIRED"
        req = request(renewal)
        assert req["path"] == "/api/auth/refresh"
        assert req["headers"]["X-Application-Name"] == app
        assert req["headers"]["Authorization"] == "Bearer " + reply(source)["body"]["refreshToken"]
    assert reply("T10-renew-other-app")["status"] == 200 and cases["T10-renew-other-app"]["issued"] == "pair"


CHECKS = [
    (["T01", "T02", "T03"], customers),
    (["T04", "T05", "T08"], grants),
    (["T06", "T07"], verification),
    (["T12"], compatibility),
    (["T09", "T10", "T11"], sessions),
]


if __name__ == "__main__":
    main()
