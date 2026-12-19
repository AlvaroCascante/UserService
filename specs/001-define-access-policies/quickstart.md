# Review the card 004 contract offline

**Goal** — Check that the [proposed contract](contracts/access.md) is internally
consistent and that a reader can predict the correct client action for
[each scenario](spec.md). This is a document review. It makes no calls to UserService,
Firebase or Trello. All examples are synthetic. Never send the example proofs to a server.

## Prerequisites

From the UserService repository root, use a POSIX shell and Python 3.9 or later
with its standard library and assertions enabled. No credentials, container, JDK,
mobile build or package installation is needed for this review.

## 1. Validate coverage and response shapes

Run the [offline checker](review.py) from the repository root. It checks the
[frozen IDs](contracts/review.md#baseline), required fields, paired credentials,
empty 204 replies and scenario decisions. Append groups such as `T01 T02 T03` to
run their story checks. Structural checks always cover all cases. Errors exit nonzero.

```sh
python3 specs/001-define-access-policies/review.py
```

For customer entry append `T01 T02 T03`. Check both providers through first sign-in,
completion, repeat and return. Only PROFILE_REQUIRED permits registration. A generic
404 has no routing authority.

For grants append `T04 T05 T08`. Compare the two code boundaries, atomic failure,
resend and expiry, a single successful acceptance, the handover before MFA, and a
revoked employee returning through a fresh invitation.

For sign-in append `T06 T07`. Verify factor challenges, deadlines, action proofs
and app scope. Only an authenticated selector can open an ADMIN session.

For Android append `T12`. Compare the body-only request with valid bearer proof
and no application header in `T03-missing-refresh`. The checker calculates absolute
UTC expiry for login, registration and renewal from each example's receipt time.

For recovery and session continuity append `T09 T10 T11`. Compare reset at 899 and
900 seconds, both response orders on refresh reuse, and logout from the second app.
Distinguish a failure before consumption from a transport timeout.

Expected output for this draft follows. The checker compares the examples with
documented outcomes, JSON snippets and renewal requests, and checks the synthetic
identifiers and credentials.

```text
T01=12 T02=20 T03=29 T04=32 T05=18 T06=48 T07=15 T08=14 T09=15 T10=22 T11=4 T12=4
1.0.0-draft · 233 cases checked · 199 baseline IDs retained
```

## 2. Walk both clients through the decisions

Give reviewers only this output, one JSON object per line. It omits message text,
expected actions, credential decisions and state effects. Append groups to restrict
the packet. Follow the [review procedure](contracts/review.md#procedure) before
comparing predictions. Offline checks cannot demonstrate runtime behavior.

```sh
python3 specs/001-define-access-policies/review.py --blind
```


Expect 233 lines, numbered C001 through C233 for this version. For CSV replace
`--blind` with `--worksheet PedalPal` or `--worksheet PedalPalStore` and redirect
stdout to a separate local file per team. Save the organizer's `--key` output with
the matching version before editing the cases. Keep the key and table below out of
the packets. Use a fresh packet if the inputs change.

| Review | Cases to compare | Passing result |
| --- | --- | --- |
| Customer entry | T01–T03 | Both providers converge on one profile and USER grant. No incorrect app, denial, empty role or outage opens registration. |
| Administrator handover | T04–T05 | One pending invitation at creation. An accepted replacement counts even before MFA, but cannot administer until verified. Removing the last one fails, including the competing request. Invitations work once. |
| Verification and choice | T06–T07 | One administrator login and MFA check, zero pairs before selection, then two separate app sessions. Stale verification requires another check. A revoked choice and both cross-app attempts are refused. |
| Independent identities | T04-work-* variants, T08 | Inherited rights respect assignments and end with ADMIN. Explicit technician grants survive. Staff revocation preserves customer access. |
| Recovery | T09 | Public acknowledgements match. Only valid confirmation changes credentials. Backup proof alone grants no session. |
| Renewal | T10–T11 | One pair issued. Any reuse invalidates both successor credentials even if the success arrives last. Repeated ADMIN logout closes one session and invalidates the selector for both apps. The other session can still renew. An outage preserves credentials and expiry prompts sign-in. |
| Transition | T12 | Compare [old and corrected examples](contracts/migration.md). Both customer envelopes remain readable. 10:00 UTC plus 3,600 seconds gives 11:00 UTC. |

## 3. Record the review decision

For each variation record version, case ID, reviewer/client, predicted action, expected
state and discrepancy. Evaluate SC-001 through SC-006 using the [success criteria](spec.md#success-criteria-mandatory).
Both teams must agree on all applicable outcomes with messages hidden. Walk through
staff-only disablement and customer rollback independently. A missing example or a
disagreement blocks contract acceptance until resolved. Rerun the checks after edits.

Later cards test the actual handlers, database transitions and clients. Card 019 owns
the isolated end-to-end rehearsal and release evidence described in the
[migration guide](contracts/migration.md).
