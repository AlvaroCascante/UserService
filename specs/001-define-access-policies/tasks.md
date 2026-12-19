---
description: "Publish and validate the versioned UserService access contract for Trello 004"
---

# Tasks: 004 — Sign-in and registration policies by application

**Input** — [Specification](spec.md) and [implementation plan](plan.md) for
[Trello 004](https://trello.com/c/GgyxLvIv/4-004-define-sign-in-and-registration-policies-for-each-application).

**Prerequisites** — [Research](research.md), [logical model](data-model.md),
[wire contract](contracts/access.md), [fixtures](contracts/examples.json),
[migration guide](contracts/migration.md), [quickstart](quickstart.md) and
[constitution](../../.specify/memory/constitution.md).

**Deliverable** — Publish one reviewed contract and its synthetic examples in this
repository. The existing `1.0.0-draft` is the starting point. Preserve correct material
and fix demonstrated gaps. Cards 005–012 and 018 own backend changes, 013–017 own
clients and store authorization, and 019 owns deployed verification. Keep Java sources,
schema migrations, live credentials and client workspaces out of this change.

## Format and path conventions

- Paths in tasks are relative to the UserService repository root. `T001` is a task.
  `T01` is a scenario group in the specification. Keep existing fixture IDs stable.
- `[P]` marks work that can overlap within the listed batch after its prerequisites.
  `[US1]` through `[US4]` refer to the four stories in the specification.
- The requested tests are offline contract checks and client decision walkthroughs.
  Add assertions to the quickstart using the Python 3 standard library. Exercise
  missing coverage before filling it. Keep passing baseline cases intact. Never
  send the example credentials to a service.
- For each new variation include `id`, `start`, `request`, `response`, `action`,
  `issued` and `effect`. Keep additions under the appropriate T01–T12 prefix.

## Phase 1: Setup

**Purpose** — Establish the review baseline and separate current behavior from proposals.

- [X] T001 [P] Run both offline blocks in `specs/001-define-access-policies/quickstart.md` from the repository root. Record the initial version, a frozen list of all current unique case IDs across T01–T12, observed results and any baseline failures in a new `specs/001-define-access-policies/contracts/review.md`. Reserve separate columns for reviewer evidence and unresolved discrepancies.
- [X] T002 [P] Check the baseline in `specs/001-define-access-policies/research.md` against `src/main/java/com/quetoquenana/userservice/controller/AuthController.java`, `src/main/java/com/quetoquenana/userservice/config/SecurityConfig.java` and `pom.xml`. Distinguish observed authentication inputs, envelopes and statuses from proposed routes, time limits and unverified deployment settings.

**Checkpoint** — The source baseline and fixture version are identifiable independently of deployment claims.

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose** — Give all four stories the same identity rules, error vocabulary and review method.

- [X] T003 [P] Reconcile the shared account, credential and grant rules in `specs/001-define-access-policies/data-model.md` with FR-001 and FR-003. Use the account rule “Preserve existing IDs. INACTIVE or BLOCKED overrides every session and enrollment path.” Apply “One credential can serve several grants. RESET requires local recovery and leaves Firebase independent. Never infer identity ownership from username or email.”
- [X] T004 [P] Add a reusable offline case selector and structural checks to `specs/001-define-access-policies/quickstart.md`. Accept one or more T01–T12 prefixes or the complete set. Check unique IDs, required fixture fields, no partial token pairs, no tokens for blocked or intermediate outcomes, and no body for 204. Replace the fixed draft count check with baseline-ID retention and a reported current count so approved additions do not break review.
- [X] T005 [P] Complete the shared decision table in `specs/001-define-access-policies/contracts/access.md` for FR-006 and FR-007. Specify precedence for absent authentication, invalid app input, denial and temporary failure. Define the exact application header, proof type, status, outcome, next step and safe error form. Distinguish protected-resource 40101 from session expiry and keep public failures independent of account existence.
- [X] T006 Reconcile `specs/001-define-access-policies/contracts/review.md` with T003–T005. Map each scenario group to its story, FR and SC identifiers, responsible clients and expected decision evidence. Set up a repeatable review that hides message text and expected answers until each reviewer records a prediction. Track new IDs separately from the frozen baseline.

**Checkpoint** — All stories can exercise their own cases without a running server. Finish T001–T006 before starting any story.

## Phase 3: User Story 1 - Register once and return as a customer (Priority: P1) — MVP

**Goal** — Distinguish first registration, return visits and rejection without granting staff access.
Covers FR-001, FR-002, FR-006 and FR-007.

**Independent test** — Run T01–T03 with fictional Google and email/password customers.
Only an eligible first sign-in opens Complete Profile. Repeated completion leaves exactly
one profile and one USER membership. Denials yield no application pair.

### Contract checks and fixtures

- [X] T007 [P] [US1] Add T01–T03 checks for GET `/api/auth/firebase-login` and POST `/api/auth/firebase-registration` in `specs/001-define-access-policies/quickstart.md`. Assert first-time 404 PROFILE_REQUIRED, both 201 success envelopes, repeat 409 without duplication, and rejection of wrong methods, invalid identities and unusable applications on every relevant path.
- [X] T008 [P] [US1] Complete T01–T03 in `specs/001-define-access-policies/contracts/examples.json` with omitted nickname, each missing required profile field, conflicting ownership and an unavailable identity verifier. Cover project mismatch and suspended or revoked customers with missing profiles. Separate each variation and give the expected state change and next screen. For first-time entry require “PROFILE_REQUIRED. No grant or session yet.”

### Implementation

- [X] T009 [US1] Reconcile the customer identity and profile decisions in `specs/001-define-access-policies/data-model.md`. Apply “A (project, UID) belongs to one person. Only verified Google or verified email/password for the configured project is eligible.” For `idNumber`, `name`, `lastname` and `nickname` preserve “One profile per person. First three input fields are required. Resolve optional nickname to a non-null string for the legacy response.”
- [X] T010 [US1] Finalize the customer entry section in `specs/001-define-access-policies/contracts/access.md`. Map verified project, UID, email, validity and revocation checks to outcomes. Specify the mandatory person fields, optional nickname, ownership conflict handling, UUID user ID and nested `data.registration.user` and `tokenResponse`. Reserve profile routing for the explicit eligible result.
- [X] T011 [US1] Run the T01–T03 walkthrough and record the case-level result in `specs/001-define-access-policies/contracts/review.md`. Trace profile, USER grants and application sessions before and after both providers, including retries. Apply “One profile and USER grant. Repeated completion for the same identity creates no duplicate. Conflicting ownership requires review.” Confirm zero pairs for denial or incomplete entry and no registration for a generic lookup failure.

**Checkpoint** — Demonstrate registration and direct return independently. Record evidence for SC-001, SC-002 and SC-003.

## Phase 4: User Story 2 - Grant and use only authorized staff access (Priority: P1)

**Goal** — Give SYSTEM, ADMIN and TECHNICIAN explicit authority, preserve independent
customer access and enforce the recorded access decisions. Covers FR-001, FR-003, FR-004, FR-005, FR-006 and FR-007.

**Independent test** — Walk T04–T08 with two applications, two administrators, one
technician and a person who is also a customer. Inspect grants and sessions after
competing operations, removal, MFA and application switching.

### Contract checks and fixtures

**Batch 1 — Grant authority and membership**

- [X] T012 [P] [US2] Add T04–T05 and T08 assertions in `specs/001-define-access-policies/quickstart.md` for creation, invitation, resend, cancellation, acceptance, ADMIN removal and technician suspension, reinstatement and revocation. Check a single winner for competing acceptances, no partial creation and last-ADMIN protection under contention and a replacement counted upon acceptance before MFA. Verify both ACTIVATED next steps in the same application. For suspension apply “SUSPENDED. Block usage and renewal for the affected grant. Reinstatement requires an authorized action.” For reinstatement apply “ACTIVE. Recheck access before issuing a new session.”
- [X] T013 [P] [US2] Extend T04–T05 and T08 in `specs/001-define-access-policies/contracts/examples.json` with one- and ten-character codes, blank and overlong codes, duplicate names, failed delivery followed by retry, acceptance immediately before and at expiry, and a revoked employee rejoining with a fresh invitation. Pair each successful grant path with a denial for the wrong actor or scope.

**Batch 2 — Sign-in and verification** (after T012 and T013)

- [X] T014 [P] [US2] Add T06–T07 checks to `specs/001-define-access-policies/quickstart.md` for local login, ADMIN login, MFA enrollment, confirmation, verification, action verification and selection. Require no pair before selection, one scoped pair per successful choice, matching-app success and cross-app denial in both directions with only the bearer changed, refusal after revocation, re-verification on expiry and identical public failures for incorrect passwords and unknown accounts.
- [X] T015 [P] [US2] Complete T06–T07 in `specs/001-define-access-policies/contracts/examples.json` with verification just before and at expiry, attempts accumulated across challenges, a consumed action proof, ACCESS_DENIED when no eligible application remains, and switching at the original verification deadline. Include a technician promotion and a grant revoked during verification.

### Implementation

- [X] T016 [US2] Consolidate application and grant constraints in `specs/001-define-access-policies/data-model.md`. Keep “Name and exact code unique, code 1–10 characters. Require both policies. Administrator sign-in is separate from customer policy.” Preserve “One current membership per person and app. Resolve roles only from active grants for the requested context.” and “One current grant per membership and explicit role. Inherited permissions are derived. Removing a role leaves independent grants intact.”
- [X] T017 [US2] Define invitation and role transitions in `specs/001-define-access-policies/data-model.md`. For SYSTEM retain “Provisioned independently. Cannot be granted by an application role or public registration.” For invitations use “One usable invitation per address, app and role. Resend supersedes prior proof. Verify the address and separately prove ownership before linking existing identities.” Apply “Email, role and application, 86,400 s” and “Single use. Never return it in administrator lists.” For new grants require “PENDING. No access. Delivery retry creates no duplicate.” For expired, cancelled or resent invitations require “Original proof unusable. Only resend creates a replacement.”
- [X] T018 [US2] Complete the grant operations in `specs/001-define-access-policies/contracts/access.md`. Require SYSTEM, fresh action proof, both policies and adminEmail for atomic app creation including Firebase-only apps. Preserve “Application, configured roles and exactly one pending ADMIN invitation appear together. Failure leaves none.” Only SYSTEM appoints or removes ADMINs. A replacement counts as ACTIVE at acceptance, even before MFA, while use still requires MFA and selection. Enforce “Refused. The count after each successful removal must be at least one active ADMIN in that app, including concurrent requests. Pending, suspended, revoked and other-app grants do not count.”
- [X] T019 [US2] Document technician management, activation and linking in `specs/001-define-access-policies/contracts/access.md`. Specify new versus existing credential proof, independent customer proof, cancellation and permitted role changes. Map ACTIVATED to ADMIN_SIGN_IN or STAFF_SIGN_IN explicitly. Apply “ACTIVE once, even under contention. Set a new local password or authenticate an existing credential without replacing it. No session until sign-in checks pass.” ADMIN inherits TECHNICIAN rights wherever supported. For location assignment preserve “Owned by PedalPalService. A role permits an action only within the person's current assignment.”
- [X] T020 [US2] Define proposed verification boundaries in `specs/001-define-access-policies/data-model.md`. For MFA use “challengeId, subject, sign-in context, purpose, nextStep, expiresAt, attempts, consumedAt, 300 s” and “One successful verification. Different app, purpose or subject fails. Five failed attempts per subject in 900 s across challenges trigger a wait.” For sensitive changes use “Operator, exact action and target, verifiedAt, 300 s maximum” and “Fresh MFA, consumed once. Never substitute a selection reference or a session refresh.”
- [X] T021 [US2] Finish local and administrator sign-in, MFA and switching in `specs/001-define-access-policies/contracts/access.md`. Require MFA for SYSTEM and ADMIN, including inherited work, and cover both technician settings. For administrator verification use “selectionRef, person, verifiedAt, expiresAt, 900 s absolute” and “Reusable solely to select eligible apps. No application rights. Switching does not extend validity. Expiry or logout from a linked session requires local sign-in and MFA before the next selection.” Recheck grants per choice. Distinguish an unprivileged selector from an app session.
- [X] T022 [US2] Run T04–T08 and record SC-001–SC-004 and SC-006 evidence in `specs/001-define-access-policies/contracts/review.md`. Verify each clarification, role scope, survival of an independent TECHNICIAN grant after ADMIN removal versus loss of inherited rights, removal under contention, assigned versus unassigned work, and one sign-in plus one MFA check yielding zero pairs before selection and two separate sessions after switching.

**Checkpoint** — The same person can administer two applications, use assigned technician permissions and lose staff access without losing their customer account.

## Phase 5: User Story 3 - Keep existing customers signed in during the transition (Priority: P1)

**Goal** — Make the customer compatibility gap and a reversible rollout demonstrable
from the contract alone. Covers FR-002 and FR-005–FR-008.

**Independent test** — Replay T12 offline. Parse both 201 customer responses, reject
the unsupported body-only renewal and compute 11:00 UTC for a 3,600-second lifetime
received at 10:00 UTC. Explain both rollback choices using only the guide.

### Contract checks and fixtures

- [X] T023 [P] [US3] Add T12 assertions to `specs/001-define-access-policies/quickstart.md` for the two legacy customer responses and POST `/api/auth/refresh`. Compare the old Android input and nested expectation with the required bearer credential, exact app header, empty body and flat result. Check expiry conversion on both entry and renewal using a fixed clock.
- [X] T024 [P] [US3] Verify and complete `T12-login`, `T12-registration`, `T12-body-only`, `T12-corrected` and `legacyAndroidExpectation` in `specs/001-define-access-policies/contracts/examples.json`. Keep the incompatible Android expectation outside successful replies. Compare `T03-missing-refresh` with the body-only case to isolate the missing app header from missing bearer proof.

### Implementation

- [X] T025 [US3] Align the baseline and compatibility sections in `specs/001-define-access-policies/contracts/access.md` with the existing controller and Android evidence in `specs/001-define-access-policies/research.md`. Show why a bare 404 cannot determine registration and how a client distinguishes 40101 access expiry, confirmed session expiry and a temporary failure.
- [X] T026 [US3] Finalize the side-by-side Android migration and rollback sequence in `specs/001-define-access-policies/contracts/migration.md`. Include code and grant inventory, ambiguous records, policies before enforcement, preserved customer envelopes, corrected renewal, profile routing, customer checks before staff enablement, staff-only disablement and restoration of a verified client and service pair. Identify the owner and required evidence where build IDs are unavailable.
- [X] T027 [P] [US3] Update only the development `X-Application-Name` value from `UserService` to `USERSERVIC` on Login, Reset, Forgot Password and Change Password in `postman/collections/5067618-c35b4642-a970-494c-92aa-8e6ba4adfd1c.json`. Parse the result and verify exactly four header value changes with no credential, URL or unrelated collection changes.
- [X] T028 [P] [US3] Document the development code and safe example usage in `postman/README.md`. Link the migration guide, distinguish the legacy reset route from the proposed confirmation flow and explain why the body-only Android example is a negative case. Keep `PEDSTORE` identified as proposed.
- [X] T029 [US3] Run the T12 walkthrough and record SC-002 and SC-005 in `specs/001-define-access-policies/contracts/review.md`. Include both expiry calculations, the request, response and expiry mismatches, separate staff-only and customer rollback decisions and either the last verified client/service build IDs with evidence or `Unverified — card 019`. The latter permits contract publication after review but blocks promotion.

**Checkpoint** — A reviewer can identify the required client correction and both rollback paths without service access.

## Phase 6: User Story 4 - Recover access and manage one session at a time (Priority: P2)

**Goal** — Specify safe local recovery, app-specific session renewal and logout.
Covers FR-004, FR-005, FR-006 and FR-007.

**Independent test** — Start T09–T11 with a customer session and two local sessions.
Account discovery, password changes, failed renewals, competing calls, repeated logout
and outages must each have a distinct, predictable effect.

### Contract checks and fixtures

- [X] T030 [P] [US4] Add T09–T11 assertions to `specs/001-define-access-policies/quickstart.md` for recovery request, confirmation, backup proof, refresh and logout. Compare all three public acknowledgements, check one issuance and zero surviving credentials after reuse in both response orders, check repeated ADMIN logout, rejection of the old selector in both apps and successful renewal in the other app, and distinguish a retryable failure from expiry with message text hidden.
- [X] T031 [P] [US4] Complete T09–T11 in `specs/001-define-access-policies/contracts/examples.json` with reset just before and at expiry, spent backup proof, failed recovery leaving sessions unchanged, reduced roles on renewal, last-role loss, an uncertain renewal response with no blind retry and unrelated-session survival. Include the expected next action and state for each branch.

### Implementation

- [X] T032 [US4] Apply the recovery transitions in `specs/001-define-access-policies/data-model.md`. For reset proof preserve “Local credential and recovery purpose, 900 s” and “Single use. Request alone changes nothing about the current login.” For backup proof retain “Credential, recovery purpose, unused state” and “Single use. Authorizes factor replacement only. Enroll and verify again before access.” Use “Expiry is exclusive.” across proof types.
- [X] T033 [US4] Complete forgot-password, reset confirmation, legacy RESET and factor recovery decisions in `specs/001-define-access-policies/contracts/access.md`. Specify uniform acknowledgements, rate limits, expired and spent proofs, and no emailed passwords in the target flow. On confirmation apply “Change password, invalidate outstanding reset links and all prior local sessions and verification references. Preserve Firebase access, grants, suspensions and MFA.”
- [X] T034 [US4] Reconcile the session model in `specs/001-define-access-policies/data-model.md` with FR-005. Account for “sessionId, userId, app, grant, method, intended service, current roles, verification time, expiry, renewal family” and “One app per session. Server supplies positive relative access lifetime. The 3,600 s example is illustrative.” Link each ADMIN session to its originating verification. Show how scope changes and termination affect existing credentials and selection.
- [X] T035 [US4] Finalize renewal and logout in `specs/001-define-access-policies/contracts/access.md`. Document exactly one issuance, immediate session termination on any reuse including rejection of both successor credentials, no cross-app renewal, current-role checks, repeated logout, outages before consumption and uncertain delivery. ADMIN logout invalidates the shared selector and closes only the selected session. Require sign-in and MFA for the next selection. For revocation require “REVOKED. End related sessions, inherited rights and pending links. Rejoining needs a new invitation.”
- [X] T036 [US4] Run the T09–T11 walkthrough and record SC-001–SC-004 in `specs/001-define-access-policies/contracts/review.md`. Compare the affected and unaffected sessions before and after each request, confirm only successful reset ends all prior local sessions in the recovery examples, and show why an outage neither starts registration nor clears credentials.

**Checkpoint** — Reviewers can predict when to retry, reauthenticate or retain access without interpreting message text.

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose** — Verify the complete release candidate, collect review evidence and publish the agreed version.

- [X] T037 [P] Run both blocks in `specs/001-define-access-policies/quickstart.md` against all cases. Verify retention of the original IDs, report actual totals by group, check all JSON snippets against fixtures, exercise every named outcome and scan examples for real identifiers or secrets. Record the repeatable commands and expected output for the revised set.
- [X] T038 [P] Audit `specs/001-define-access-policies/contracts/access.md` against FR-001–FR-008, all recorded clarifications and `.specify/memory/constitution.md`. Check proof, inputs, status, next actions and role exclusions in allowed and denied examples. For USER verify “No staff, platform or administration rights”, for TECHNICIAN “No membership management”, for ADMIN “No appointment/removal of ADMINs, no SYSTEM, no implied USER, no unrestricted store access” and for SYSTEM “No automatic store record access or public enrollment”. Keep legacy formats and future behavior explicit. Confirm no application, migration or client changes are included.
- [ ] T039 Capture independent PedalPal and PedalPalStore predictions in `specs/001-define-access-policies/contracts/review.md` for each applicable case with messages and expected answers hidden. Record version, case ID, client, reviewer, predicted action, credential and state effects, discrepancies and actual evidence. Keep missing reviews visibly pending. Do not substitute automated checks for client review.
- [ ] T040 Resolve every reported discrepancy in `specs/001-define-access-policies/contracts/access.md`, `specs/001-define-access-policies/contracts/examples.json` and `specs/001-define-access-policies/contracts/migration.md` as applicable. Rerun affected and full checks, repeat affected client reviews and record outcomes against SC-001–SC-006 in `specs/001-define-access-policies/contracts/review.md`. Require all applicable decisions to agree before marking the contract accepted.
- [ ] T041 Apply the agreed document version consistently in `specs/001-define-access-policies/contracts/access.md`, `specs/001-define-access-policies/contracts/examples.json`, `specs/001-define-access-policies/contracts/migration.md`, `specs/001-define-access-policies/quickstart.md` and `specs/001-define-access-policies/contracts/review.md`. Check the rollback instructions and recorded compatibility status. Require verified build IDs for deployment under card 019 only. Preserve the proposed status of unverified environment values.
- [ ] T042 Link the reviewed version, policy matrix, synthetic examples, migration guide and validation instructions from the root `README.md`. Check links from the repository root and `postman/README.md`, rerun the offline checks and confirm the publication diff is confined to contract documentation, fixtures and the four intended Postman headers.

**Checkpoint** — Every scenario and success criterion has review evidence. Server enforcement, actual deployment verification and release decisions remain separate.

## Dependencies & Execution Order

### Phase dependencies

```text
T001 + T002 → T003 + T004 + T005 → T006
                                    ├─ US1  T007–T011   P1  customer MVP
                                    ├─ US2  T012–T022   P1  grants and selection
                                    ├─ US3  T023–T029   P1  compatibility
                                    └─ US4  T030–T036   P2  recovery and sessions
All four story checkpoints → T037 + T038 → T039 → T040 → T041 → T042
```

### User story dependencies

- All stories depend on T006. Each can use the draft examples independently. US3
  reviews the customer and renewal formats shared with US1 and US4. US4 uses the
  grant and verification rules covered by US2.
- Implement the P1 stories in number order, then P2. Serialize edits to the same
  artifact across stories. In particular, keep one writer each for `quickstart.md`,
  `examples.json`, `access.md`, `data-model.md` and `review.md`.
- The initial customer increment is independently reviewable. Publishing card 004
  requires all four stories. Contract review does not depend on running future endpoints.

### Within each user story

Write the offline checks and synthetic cases first. Run the checks, resolve differences
against the spec, reconcile the model and wire behavior, then record evidence. Use the
implementation plan's service and repository boundaries as constraints for future cards.
Use the existing documents as the authoritative source, without creating competing
versions of the contract.

### Parallel execution examples by user story

| Story | Ready together | Continue in order |
| --- | --- | --- |
| US1 | T007 quickstart and T008 customer fixtures | T009 → T010 → T011 |
| US2 | T012 checks and T013 grants, then T014 checks and T015 verification cases | T016 → T017 → T018 → T019 → T020 → T021 → T022 |
| US3 | T023 compatibility checks and T024 examples | T025 → T026 → (T027 collection + T028 Postman guide) → T029 |
| US4 | T030 recovery checks and T031 renewal fixtures | T032 → T033 → T034 → T035 → T036 |

At setup run T001 with T002. In the foundation run T003, T004 and T005 together.
After all stories run T037 with T038. Start each batch only when its inputs are ready.

## Implementation Strategy

### MVP first

Finish phases 1–3. Demonstrate first registration, a duplicate submission, return
sign-in and rejection for an invalid application. Stop at T011 for the first review.

### Incremental delivery

1. Validate customer entry, then staff authority and the customer transition in the P1 review.
2. Validate recovery, session continuity and both rollback choices in the second review.
3. Publish the reviewed contract once the evidence supports the six success criteria.
   Record deployment-specific verification separately with card 019.

### Parallel team strategy

One reviewer can develop the offline expectations while another prepares the corresponding
synthetic examples. Reconcile both before updating the shared contract. Keep independent
client predictions separate until comparison.

## Notes

Freeze the baseline IDs at T001. New variations may increase the total.
Never mark an unperformed review complete. Preserve the existing requirements-quality
checklist as a record of specification review.
