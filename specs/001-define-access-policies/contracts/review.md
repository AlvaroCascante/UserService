# Card 004 review · 1.0.0-draft

**Decision pending.** The [contract](access.md) requires independent predictions
from both clients. Offline checks establish consistency of synthetic examples only.

## Baseline

At UserService `d75be9e` the original [quickstart](../quickstart.md) passed both
blocks from the repository root. The first reported 199 unique cases in T01–T12.
The second printed nine masked cases. Both exited successfully. No baseline failures.
The following IDs are frozen for retention checks even when new cases are added.

<details>
<summary>Original 199 case IDs</summary>

```text
T01-google-new
T01-google-complete
T01-google-repeat
T01-google-return
T01-password-new
T01-password-complete
T01-password-repeat
T01-password-return
T02-invalid-login
T02-invalid-register
T02-expired-login
T02-expired-register
T02-revoked-login
T02-revoked-register
T02-disabled-login
T02-disabled-register
T02-wrong-project-login
T02-wrong-project-register
T02-unverified-login
T02-unverified-register
T02-suspended-membership
T02-revoked-membership
T03-local-customer
T03-USERSERVIC-login
T03-USERSERVIC-register
T03-PEDSTORE-login
T03-PEDSTORE-register
T03-missing-login
T03-missing-register
T03-missing-refresh
T03-missing-select
T03-blank-login
T03-blank-register
T03-blank-refresh
T03-blank-select
T03-unknown-login
T03-unknown-register
T03-unknown-refresh
T03-unknown-select
T03-inactive-login
T03-inactive-register
T03-inactive-refresh
T03-inactive-select
T03-no-sign-in-policy-login
T03-no-sign-in-policy-register
T03-no-sign-in-policy-refresh
T03-no-sign-in-policy-select
T03-no-enrollment-policy-login
T03-no-enrollment-policy-register
T03-no-enrollment-policy-refresh
T03-no-enrollment-policy-select
T04-create
T04-customer-app
T04-email
T04-duplicate
T04-policy
T04-missing-enrollment
T04-unauthorized
T04-appoint
T04-last-absent
T04-last-pending
T04-last-suspended
T04-last-revoked
T04-last-other-app
T04-remove
T04-race
T04-deny-removal
T04-grant-ADMIN
T04-grant-SYSTEM
T04-self
T04-cross
T04-technician
T04-invite
T04-work-assigned
T04-work-unassigned
T04-work-customer-app
T04-accepted-before-mfa
T04-retain-technician
T05-new
T05-existing
T05-admin
T05-expired
T05-used
T05-cancelled
T05-superseded
T05-wrong-app
T05-concurrent-loser
T05-resend
T05-resend-denied
T05-cancel
T05-cancel-denied
T05-admin-successor
T06-optional
T06-admin-ENROLL
T06-admin-VERIFY
T06-admin-credentials
T06-system-ENROLL
T06-system-VERIFY
T06-required-tech-ENROLL
T06-required-tech-VERIFY
T06-opted-in-tech-VERIFY
T06-enroll
T06-enroll-denied
T06-confirm
T06-confirm-denied
T06-verified
T06-no-mfa-admin
T06-verified-SYSTEM
T06-verified-TECHNICIAN
T06-confirm-technician
T06-invalid
T06-expired
T06-replayed
T06-wrong-subject
T06-wrong-purpose
T06-wrong-app
T06-revoked-during-check
T06-no-eligible-apps
T06-limit
T06-promoted
T06-stale
T06-action
T06-action-denied
T06-select
T06-switch
T06-unknown-selection
T06-expired-selector
T06-revoked-choice
T06-wrong-purpose-selector
T06-wrong-admin-role
T06-scope-STOREA-STOREA
T06-scope-STOREB-STOREA
T06-scope-STOREA-STOREB
T06-scope-STOREB-STOREB
T07-inactive-login
T07-inactive-refresh
T07-blocked-login
T07-blocked-refresh
T07-absent-login
T07-absent-refresh
T07-suspended-login
T07-suspended-refresh
T07-revoked-login
T07-revoked-refresh
T07-roleless-login
T07-roleless-refresh
T07-wrong-password
T07-unknown-user
T07-pending
T08-email
T08-link
T08-link-denied
T08-firebase
T08-tech
T08-suspend
T08-suspend-denied
T08-reinstate
T08-reinstate-denied
T08-revoke
T08-revoke-denied
T09-known
T09-unknown
T09-firebase-only
T09-reset-required
T09-confirm
T09-success
T09-expired
T09-reused
T09-wrong-user
T09-limit
T09-backup
T09-backup-invalid
T10-winner
T10-concurrent-loser
T10-replay
T10-expired
T10-after-logout
T10-malformed
T10-access-token
T10-selector
T10-wrong-app
T10-logout-first
T10-logout-repeat
T10-logout-denied
T10-reject-successor-access
T10-reject-successor-refresh
T10-admin-logout
T10-admin-logout-repeat
T10-admin-closed
T10-reselect-PEDPAL
T10-reselect-PEDSTORE
T10-renew-other-app
T11-outage
T11-renew-outage
T11-expired
T12-login
T12-registration
T12-body-only
T12-corrected
```

</details>

## Client evidence

| Version | Case ID | Client | Reviewer | Predicted action | Credentials | State change | Evidence | Open discrepancy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1.0.0-draft | All applicable | PedalPal | Pending | — | — | — | Pending | Unknown |
| 1.0.0-draft | All applicable | PedalPalStore | Pending | — | — | — | Pending | Unknown |

## Procedure

1. Run the [two offline commands](../quickstart.md). Freeze the version and inputs.
   Archive the matching `--key` output privately.
   Hand each team its own blind output. Keep the comparison table and fixtures private
   until both have recorded predictions. Ownership below indicates the primary audience.
   Both teams review shared flows. For any excluded case record why it does not apply.
2. For each applicable case and client, replace the summary placeholder above with
   a row containing the version, ID, named reviewer, predicted action, credential and
   state changes and dated evidence. Preserve the original submission before comparing.
3. Map the neutral number back to the fixture ID using the archived key.
   Compare against `action`, `issued` and `effect` in [examples.json](examples.json).
   Track discrepancies separately from review evidence. Correct, rerun the group and
   full set, then request fresh predictions on changed cases. Any missing review or
   unresolved discrepancy blocks acceptance. Keep build compatibility separate.

| Group | Story | FR | SC | Primary clients | Evidence to compare |
| --- | --- | --- | --- | --- | --- |
| T01 | US1 | 001, 002, 006, 007 | 001–003 | PedalPal | Profile count and return route |
| T02 | US1 | 001, 002, 006 | 001–003 | PedalPal | Denial before profile routing |
| T03 | US1 | 001, 005, 006 | 001–003 | Both | Header, context and method |
| T04 | US2 | 001, 003, 004 | 001–004 | Both | SYSTEM authority, removal and inherited scope |
| T05 | US2 | 003, 006 | 001–004 | Both | One acceptance, role-specific sign-in |
| T06 | US2 | 001, 004, 005 | 001–004, 006 | Both | MFA, selection and isolation |
| T07 | US2 | 001, 006 | 001–003 | Both | Denial or activation |
| T08 | US2 | 003, 005 | 001–004 | Both | Independent credentials and grants |
| T09 | US4 | 004, 006 | 001–004 | Both | Recovery and unaffected identities |
| T10 | US4 | 005, 006 | 001–004 | Both | Replay, logout and surviving sessions |
| T11 | US4 | 005, 006 | 001–002 | Both | Retry or sign-in |
| T12 | US3 | 002, 005–008 | 001, 002, 005 | PedalPal | Legacy replies, clocks and rollback |

FR-007 applies to every case. The story records below identify additions to the
frozen set. All walkthrough results are offline observations, separate from T039.

## Offline walkthroughs

### US1 · SC-001, SC-002, SC-003

For each of `T01-google-*` and `T01-password-*`, count profiles / USER grants /
sessions. New login stays at 0/0/0 with PROFILE_REQUIRED. Completion yields 1/1/1.
Repeat returns 409 and stays at 1/1/1. A later return starting signed out goes from
1/1/0 to 1/1/1 with the same UUID. Missing fields leave 0/0/0. Omission of nickname
succeeds. T02 and T03 preserve prior state and issue zero pairs. Neither a generic
lookup failure nor a verifier outage opens registration.

Passed all 61 cases in `T01 T02 T03`. Added IDs since the baseline

- `T01-no-nickname`
- `T01-missing-idNumber`
- `T01-missing-name`
- `T01-missing-lastname`
- `T02-verifier-register`
- `T02-conflict-register`
- `T02-verifier-login`
- `T02-conflict-login`
- `T02-suspended-register-membership`
- `T02-revoked-register-membership`

### US2 · SC-001 through SC-004 and SC-006

T04 creation is atomic for local and Firebase products. Only SYSTEM appoints or
removes ADMIN. T04-remove and T04-race leave one active administrator. A pending
replacement fails, acceptance counts immediately and still issues no session.
The outgoing administrator loses inherited work rights. An explicit technician grant
survives. T04-work variants allow only assigned work in an app with TECHNICIAN.
T05-new plus T05-concurrent-loser gives one activation. Reuse and expiry fail.
T06-admin-VERIFY → T06-verified → T06-select → T06-switch yields one login,
one MFA check and 0 → 1 → 2 sessions. Both matching operations succeed, both
cross-app requests fail. T07 restrictions block entry and renewal. T08 revocation
ends staff access while preserving the customer session. Re-entry requires a fresh grant.

Passed all 127 cases in `T04 T05 T06 T07 T08`. Added IDs since the baseline

- `T04-code-min`
- `T04-code-max`
- `T04-code-blank`
- `T04-code-long`
- `T04-duplicate-name`
- `T05-delivery-failed`
- `T05-delivery-retry`
- `T05-before-expiry`
- `T05-at-expiry`
- `T06-before-expiry`
- `T06-at-expiry`
- `T06-limit-across`
- `T06-consumed-action`
- `T06-last-switch`
- `T06-deadline`
- `T08-reinvite`
- `T08-reinvite-denied`
- `T08-rejoin`

### US3 · SC-002 and SC-005

T12-login and T12-registration retain the nested customer and token response.
T12-body-only fails without bearer authentication (401). T03-missing-refresh
isolates missing app context (400). T12-corrected sends both headers without a
body and reads a flat pair (200). The Android nested expectation is separate.
Entry and renewal each give 10:00 UTC + 3,600 seconds = 11:00 UTC on 2026-12-19.
Treating the duration as a timestamp would expire the pair immediately.

For staff failure, disable staff issuance and preserve customer sessions. For customer
regression, stop promotion and restore only a verified client/service pair and policy
snapshot. **Unverified — card 019**. No compatible build IDs or rehearsal evidence
are available here. Block promotion until the release owner supplies both.

Passed all 4 cases in `T12`. All IDs retained without additions.

### US4 · SC-001 through SC-004

T09 request variants show identical 204 acknowledgements. Failed or spent proofs
preserve the two local sessions and one customer session. Confirmed reset leaves
only the customer session. Backup authorizes setup alone. T10 rotation issues one
pair. Both response orders end with zero usable credentials after reuse. Reducing
grants preserves allowed scope only. With no role, renewal fails. Repeated ADMIN
logout closes PEDSTORE and invalidates both selector attempts. PEDPAL still renews.
T11 pre-consumption outage retains credentials for retry. Uncertain delivery forbids
retrying the same proof. Confirmed expiry clears one session. None opens registration.

Passed all 41 cases in `T09 T10 T11`. Added IDs since the baseline

- `T09-before-expiry`
- `T09-at-expiry`
- `T09-backup-spent`
- `T10-reduced`
- `T10-last-role`
- `T11-uncertain`

## Release review

T037 and T038 passed for `1.0.0-draft`. Both [quickstart commands](../quickstart.md)
ran from the repository root. The first verified 233 cases including all 199 original
IDs, 34 additions and 22 machine outcomes. The second emitted 233 masked records.
Both client worksheets were checked against the neutral case numbers and masked output.
No real credentials or customer identifiers were found in the synthetic cases.
All documented JSON samples and the two renewal requests match their fixtures.

| Requirements | Evidence checked | Offline decision |
| --- | --- | --- |
| FR-001, FR-002 | T01–T03, T07, role matrix | Identity and grant checks precede profile routing. |
| FR-003, FR-004 | T04–T09 | All eight clarifications traced across handover, role inheritance, mandatory MFA, selection and session cases including T10. |
| FR-005, FR-006 | T06, T09–T12 | Replay, logout and error routing keep separate scopes. Machine outcomes and next steps determine the action. |
| FR-007 | All groups | Allowed and denied exchanges for each operation. Required proof, headers, response shapes and all four role exclusions checked. |
| FR-008 | T12, migration guide, Postman | Four development header corrections verified. Both rollback paths documented. Deployment evidence pending. |

The draft preserves customer formats and distinguishes new operations. The proposed
controller, service, persistence and error boundaries follow constitution I–V.
No Java, Flyway or mobile implementation changes. The offline checker lives beside
the specification. Repository setup also covers local environment files, Gradle
state and temporary files in `.gitignore`.

**T039 pending.** No independent predictions were available in the project or in
the card's comments, checklists or attachments. The two worksheets are blank.
Keep T040–T042 pending until reviewers provide evidence and discrepancies are resolved.
This draft has no publication approval.
