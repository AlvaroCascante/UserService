# UserService access contract · 1.0.0-draft

**Audience** — PedalPal, PedalPalStore, platform operators and UserService maintainers.
This is a review draft for [card 004](../spec.md). Only the **baseline** describes
existing service behavior. All other sections specify proposed behavior. Use the
[policy matrix and transitions](../data-model.md) for authority and [examples.json](examples.json)
for complete synthetic exchanges. The version labels this document and its examples.

## Reading the examples

Each independent case supplies `id`, `start`, `request`, `response`, `action`, `issued`
and `effect`. The T-number matches the specification. Read `start` as a precondition,
including the state represented by the synthetic credentials. Symbolic values beginning
with `demo-` are inert labels, including the Basic examples. They are never usable
credentials. A null body means no content. An effect describes the business change.
Failure counters and audit events can still advance on a denial.

## Baseline and compatibility

All paths begin at the service root. The following six paths are relative to
`/api/auth/`. The application header is `X-Application-Name`.

| Existing operation | Current request | Current successful reply |
| --- | --- | --- |
| GET `firebase-login` | Application header, bearer Firebase ID token | 201, customer envelope |
| POST `firebase-registration` | Same proof and header, person and optional nickname | 201, customer envelope |
| POST `login` | Application header, HTTP Basic, no body | 200, flat token pair |
| POST `refresh` | Application header, bearer refresh credential, no body | 200, flat token pair |
| POST `forgot-password` | Public, `username` | 204, legacy temporary password process |
| POST `reset` | Basic, `newPassword` | 204, legacy reset |

The two existing password routes do not require the application header today.
Current errors vary by handler. A generic 404 does not establish eligibility.
Current `POST /api/applications` accepts name, code and optional description/isActive.
It returns `201 data.application`. The proposed onboarding inputs and routes below
require coordinated adoption. See [migration](migration.md).

### Android transition

The [client baseline](../research.md#5-renew-one-session-and-protect-the-customer-transition)
sends a body without the two headers and expects a nested reply. T12-body-only fails
authentication first. T03-missing-refresh supplies bearer proof and isolates the
missing app header. T12-corrected returns the flat pair. For entry and renewal add
relative seconds to the receipt time. Only a login 404 with PROFILE_REQUIRED routes
to registration. On protected-resource 40101 coordinate one renewal. SESSION_EXPIRED
requires sign-in. TEMPORARY_FAILURE preserves the session.

## Target conventions

- Require HTTPS. Use JSON for nonempty bodies. All stated fields are required unless
  listed as optional. Send the exact code in `X-Application-Name`. `PEDPAL` selects the
  customer product and `PEDSTORE` illustrates the store. `USERSERVIC` identifies the
  verification or SYSTEM context. It never grants SYSTEM by itself.
- Use `Authorization: Basic <credentials>` only for local password proof on the allowed
  operations. `Authorization: Bearer <proof>` must have the exact purpose named for the
  operation. Validate subject, validity, issuer and intended service as appropriate.
  Selection, action, refresh and application credentials are not interchangeable.
- Validate app, policy, grant, identity, state and verification again before issuance.
  Ignore supplied roles on sign-in. Never return an application pair on a challenge,
  selector, failure or activation. Never expose passwords, link proofs, QR setup material
  or personal payloads in logs. Use non-cacheable responses for sensitive material.
- A successful application session returns `accessToken`, `refreshToken` and a positive
  integer `expiresIn` in seconds. Compute expiry from receipt. Only Firebase successes
  nest this object. Authorization is scoped to the selected application and intended
  service. A client cannot add roles or turn a refresh into an application switch.
- Interpret status and the operation's response shape first. For successful intermediate
  steps read `outcome` and `nextStep` at the top level. For errors read `data.outcome`.
  Never branch on localized `message`. Preserve existing numeric error codes where
  clients depend on them. The new selector outcome is a proposed contract name.

### Limits on authority

| Role | Excluded operations |
| --- | --- |
| USER | No staff, platform or administration rights |
| TECHNICIAN | No membership management |
| ADMIN | No appointment/removal of ADMINs, no SYSTEM, no implied USER, no unrestricted store access |
| SYSTEM | No automatic store record access or public enrollment |

These exclusions apply to direct calls as well as application screens. For new service
work use request DTOs and commands, domain services and explicit `dto.result` payloads.
Preserve the [existing package and persistence rules](../../../.specify/memory/constitution.md).

### Decision order

Use the first conclusive result. Public recovery never reveals whether a username exists.

| Check | Decision |
| --- | --- |
| Required authentication absent | 401 INVALID_CREDENTIALS before app validation. A JSON refresh field cannot replace bearer proof. |
| Required app code missing or blank after authentication | 400 INVALID_INPUT. Correct the header. |
| Unknown or inactive app, missing policy, forbidden sign-in method or known ineligible grant | 403 ACCESS_DENIED. Stop before enrollment or issuance. |
| Required verifier unavailable before a decision or change | 503 TEMPORARY_FAILURE. Preserve the session. Retry only if safe. |
| Eligible request | Use the operation's result below. Only protected-resource HTTP 401 with code `40101` initiates renewal. SESSION_EXPIRED ends it. |

Verify identity before disclosing account state. Invalid proof uses the operation's
credential, challenge or link error. Use custom exceptions and `ControllerExceptionAdvice`
with the same public format for authentication failures before the controller.

### Customer entry

| Method and path | Request | Decision and client action |
| --- | --- | --- |
| GET `/api/auth/firebase-login` | PEDPAL, bearer Firebase ID token | 201 existing profile → open account. 404 PROFILE_REQUIRED → complete profile. Denials and outages never open registration. |
| POST `/api/auth/firebase-registration` | Same header and proof. `person.idNumber`, `person.name`, `person.lastname` and optional `nickname` | 201 → open account. A repeat by the same verified owner returns 409 ALREADY_REGISTERED → sign in. An unresolved identity conflict never links accounts. |

Success uses `message`, `errorCode: 0` and `data.registration` containing `user` and
`tokenResponse`. User fields are `userId` (UUID string), `idNumber`, `name`, `lastname`,
`username`, `nickname`, `applicationName` and `applicationCode`. Keep required strings
non-null. Preserve Google and verified email/password examples. Only a verified,
eligible first-time customer may receive the legacy profile signal.

Validate the configured project, UID, token validity and revocation first. Invalid,
expired, revoked or wrong-project proof yields 401 INVALID_CREDENTIALS. Disabled or
unverified identities, suspended or revoked grants, and conflicting ownership yield
403 ACCESS_DENIED even without a profile. Resolve ownership conflicts separately.
An unavailable verifier yields 503 TEMPORARY_FAILURE. These decisions apply to both
routes. Missing required person fields yield 400 INVALID_INPUT without a partial
profile. The omitted nickname example returns an empty string. Repeat completion
preserves the original profile, USER grant and any existing session.

### Local sign-in and administrator switching

| POST path | Application and proof | Success or next step |
| --- | --- | --- |
| `/api/auth/login` | PEDSTORE for staff or USERSERVIC for SYSTEM, Basic, no body | 200 flat pair after all checks, or 200 ACTIVATION_REQUIRED, RESET_REQUIRED or MFA_REQUIRED. A direct staff login cannot bypass ADMIN verification. |
| `/api/auth/admin/login` | USERSERVIC, Basic, no body | Verified candidates must complete MFA. Return 200 MFA_REQUIRED. Pending and reset states follow the same limited steps. |
| `/api/auth/admin/select` | Chosen target code, bearer selection reference, no body | Recheck current ADMIN grant. 200 flat pair for that one app. Reuse the selection reference to switch while verification remains valid. |

SYSTEM and ADMIN must enroll if needed and verify even for inherited technician work.
A technician with optional MFA can skip it only if unenrolled. Promotion requires
a new ADMIN sign-in. Deny a grant revoked during verification. A consumed action
proof triggers fresh VERIFY_ACTION for an otherwise authorized caller. The original
challenge and selector deadlines are exclusive. Switching never restarts the clock.

After successful administrator MFA, return only eligible applications. The selection
reference authorizes listing and choosing targets, never business operations. Example
`T06-verified` returns this intermediate result.

```json
{
  "outcome": "APPLICATION_SELECTION_REQUIRED",
  "selectionRef": "demo-selector",
  "expiresIn": 900,
  "applications": ["PEDPAL", "PEDSTORE"]
}
```

An empty choice set returns 403 ACCESS_DENIED. A removed grant cannot be selected even
if displayed earlier. A stale selector returns 401 REAUTH_REQUIRED. Repeat local sign-in
and MFA. Do not destroy unrelated sessions. Granting ADMIN requires a fresh authorized
session before using the new rights. A technician refresh cannot promote itself.

The `T06-scope-*` cases use two synthetic apps with identical technician policies
and a common administrator. For the same target, vary only the bearer credential.
An app mismatch returns 403 ACCESS_DENIED before any action challenge or grant change,
even when the person also administers the target. Matching credentials with valid action
proof yield 201 INVITED. Each case starts from the same state independently.

### Verification and recovery

Paths are relative to `/api/auth/`. Use the originating application or USERSERVIC for
administrator verification. A 200 MFA_REQUIRED result supplies `challengeId`, `nextStep`
and remaining `expiresIn` seconds. The next step is ENROLL, CONFIRM, VERIFY or
VERIFY_ACTION. Use the [time and attempt rules](../data-model.md#verification-and-time).

| POST path | Proof and fields | Response and action |
| --- | --- | --- |
| `mfa/enroll` | Limited enrollment `challengeId` | 200 MFA_REQUIRED with one-time setup material and CONFIRM. Show setup securely. |
| `mfa/confirm` | `challengeId`, first `proof` | Activate once. 200 with the result for the verified context. The first confirmation may also return `recoveryCodes`. Display them once before continuing. |
| `mfa/verify` | `challengeId`, `proof`. For a sensitive action also send the matching bearer session. | 200 flat pair for eligible SYSTEM or technician, application selection for ADMIN, or ACTION_VERIFIED with `actionProof` and `expiresIn` for a bound action. |
| `mfa/recover` | Recovery-eligible challenge after primary proof, `challengeId`, `backupCode` | 200 MFA_REQUIRED with a replacement ENROLL challenge only. Verify the replacement before access. Notify the owner of factor changes. |
| `forgot-password` | App code and `username`, no authorization | Identical 204 and comparable response time for known, unknown and Firebase-only addresses. Show generic acknowledgement. Only eligible local accounts receive a link. |
| `reset/confirm` | App code, `resetProof`, `newPassword` | 204. End prior local sessions and outstanding links, then sign in again. Retain MFA and suspended states. |
| `invitations/accept` | Target app, `invitation`. New user supplies `newPassword`. Existing local user proves ownership with Basic. Linking a customer also requires independent `identityProof`. | 200 ACTIVATED with required `nextStep` from the accepted role. Keep existing passwords unchanged. |

Require control of the invited address and match the exact app and role. Concurrent
acceptance consumes the invitation once. Return 410 LINK_INVALID for the loser.
Existing users retain their password. Customer linking needs separate Firebase
proof even with matching emails. Preserve that customer session on staff changes.

For invitation acceptance, use `{"outcome":"ACTIVATED","nextStep":"ADMIN_SIGN_IN"}`
for ADMIN and `{"outcome":"ACTIVATED","nextStep":"STAFF_SIGN_IN"}` for TECHNICIAN.
Route to `/api/auth/admin/login` or `/api/auth/login` respectively. Never infer the
destination from the app code. Neither response grants a session.

Return 429 RATE_LIMITED with a positive Retry-After in seconds for excessive recovery
requests. Apply the same limit regardless of account existence. The examples use a
900-second wait. Never email a password. A link expires at 900 seconds. Reject
expired, spent or mismatched proof with 410 LINK_INVALID and keep existing sessions.
Only successful confirmation changes the password and ends all prior local sessions,
reset links and verification references. Preserve customer credentials and MFA.
A spent backup code yields 401 CHALLENGE_INVALID. A valid one permits only replacement
enrollment. Confirm the new factor before granting access.

Setup and backup material belongs only to enrollment. The reply to verification must
never reuse a consumed challenge. Replacing a factor invalidates prior recovery proofs.
`RESET_REQUIRED` starts the recovery process. `ACTIVATION_REQUIRED` directs the verified
person to their existing invitation. Neither response includes a reset or invitation link.

### Grants and application creation

These proposed management operations use a current bearer access credential and fresh
proof in `X-Action-Proof` for mutations. A missing or stale proof for an otherwise
authorized actor returns 200 MFA_REQUIRED with VERIFY_ACTION. Verify the challenge,
then repeat exactly the bound operation with the single-use action proof. Deny
unauthorized actors before issuing an action challenge.

SYSTEM sends USERSERVIC in the header. An ADMIN sends its selected application code.
Management targets below use a code in `{code}`. The existing UUID-based management
routes require the same policy before rollout. They cannot remain an alternate grant path.

| Method and path | Authority and inputs | Outcome |
| --- | --- | --- |
| POST `/api/applications` | SYSTEM. `name`, unique `code`, `signInPolicy`, `enrollmentPolicy`, `adminEmail`. Optional `description`, `isActive`, `technicianMfa`. | 201 APPLICATION_CREATED with code, configured roles and one PENDING administrator invitation. No partial creation. |
| POST `/api/applications/{code}/invitations` | SYSTEM for ADMIN or own-app ADMIN for TECHNICIAN. `email`, `role`. | 201 INVITED with `invitationId`. Never return the link proof. |
| POST `/api/applications/{code}/invitations/{id}/resend` | Same grant authority, no body | 200 INVITED with replacement ID. Earlier link fails. |
| DELETE `/api/applications/{code}/invitations/{id}` | Same grant authority | 204. Cancel pending invitation only. |
| DELETE `/api/applications/{code}/admins/{grantId}` | SYSTEM only, another active ADMIN must remain | 204. End grant and inherited rights. 409 LAST_ADMIN when this would remove the last active administrator. |
| POST `/api/applications/{code}/technicians/{membershipId}/{action}` | Own-app ADMIN. Action is `suspend`, `reinstate` or `revoke`. No body. | 204. Update only that grant and affected sessions. |

Validate SYSTEM and fresh action proof before creation. A blank code, a code over
ten characters, a missing policy or invalid email returns 400 INVALID_INPUT.
Duplicate names and codes return 409 NAME_IN_USE and CODE_IN_USE respectively.
Create the application, configured roles and first pending ADMIN invitation together,
including for Firebase-only customers. Any validation failure leaves all three absent.
A subsequent delivery failure leaves one pending invitation. Retry through authorized
resend with fresh proof. Replacement invalidates the previous link. Cancellation,
expiry at 86,400 seconds and prior use each prevent acceptance. A revoked technician
must receive a fresh invitation. Acceptance never restores old sessions.

A successor counts toward the last-ADMIN rule on valid acceptance, even before MFA.
SYSTEM may then remove the previous ADMIN. This can temporarily leave no administrator
ready to act. ADMIN access still requires MFA and application selection. Removal ends
inherited technician rights but preserves any independently assigned technician grant.

For the two products use FIREBASE + PUBLIC or LOCAL + INVITATION respectively.
These are independent policy fields. Administrator entry always uses local credentials
and MFA. OPTIONAL and REQUIRED are the example technician settings. Only SYSTEM may
appoint or remove ADMINs. A technician role never authorizes membership changes.
An ADMIN inherits technician operations only where supported and only within assigned
locations. The `T04-work-*` examples distinguish a successful ADMIN session from
permission to perform the subsequent store action. Store endpoints belong to card 014.

### Session continuity

| POST path | Request | Result |
| --- | --- | --- |
| `/api/auth/refresh` | Exact app, bearer refresh credential, no body | 200 new flat pair with current authorized roles. Replace both credentials together. |
| `/api/auth/logout` | Exact app, bearer refresh credential for selected session, no body | 204 for closure or a matching repeat. Close the selected session and invalidate its originating ADMIN selector if present. Mismatched app → 403. |

A protected-resource 401 with existing numeric code `40101` signals expired **access**.
Coordinate one renewal at a time per session. A confirmed **session** expiry ends renewal.
The first accepted request consumes the credential and issues a new pair. Any second use
of the spent refresh token returns 401 SESSION_EXPIRED and immediately invalidates every
access and refresh credential in that session, including the new pair. There is no
duplicate-request exception. A late successful response cannot undo SESSION_EXPIRED.
Clear the affected session and require sign-in again. Other sessions remain valid.

On ADMIN logout, discard the shared `selectionRef`. UserService rejects any further
selection with that reference, including reopening the same app, with 401 REAUTH_REQUIRED.
Repeat sign-in and MFA before the next selection. Existing sessions in other applications
can still renew. Repeated logout returns 204 without affecting a newer sign-in or selector.

Recalculate grants on renewal. Drop lost roles and assignments. Deny with 403
ACCESS_DENIED after loss of the last permitted role. Revocation also ends associated
sessions, inherited rights and pending links. Rejoining requires a new invitation.

A known failure before consumption returns 503 TEMPORARY_FAILURE and permits retry.
In T11-uncertain the client timed out after dispatch. A null status represents no HTTP
reply. Here `issued: none` records zero credentials received. Server consumption is
unknown. Never resend that proof. Sign in again if reconciliation is unavailable.
See [session transitions](../data-model.md#decision-order).

### Error decisions

Example `T03-local-customer` returns HTTP 403 with a safe custom error envelope.

```json
{"message":"Request could not be completed","errorCode":403,"data":{"outcome":"ACCESS_DENIED"}}
```

| Status | Outcome | Next action |
| --- | --- | --- |
| 400 | INVALID_INPUT | Correct missing or blank fields or app code. |
| 401 | INVALID_CREDENTIALS | Retry sign-in. Wrong passwords and unknown users receive identical public results. |
| 401 | CHALLENGE_INVALID | Restart verification. Never issue tokens for invalid, expired or replayed proof. |
| 401 | SESSION_EXPIRED | Clear the affected session and sign in. |
| 401 or 403 | REAUTH_REQUIRED | Repeat administrator authentication for expired or invalidated selection or newly elevated access. |
| 403 | ACCESS_DENIED | Stop. No alternate app, enrollment or role fallback. |
| 404 | PROFILE_REQUIRED | Complete Profile only on the eligible customer login path. |
| 409 | ALREADY_REGISTERED, CODE_IN_USE, NAME_IN_USE, LAST_ADMIN | Sign in, choose another code, choose another name or activate another ADMIN respectively. |
| 410 | LINK_INVALID | Request a replacement invitation or recovery link. |
| 429 | RATE_LIMITED | Wait for `Retry-After` in seconds. Apply public recovery limits independently of account existence. |
| 503 | TEMPORARY_FAILURE | Keep credentials, offer retry. Do not register or clear a session. |

Missing authentication takes precedence over malformed application input. Never reveal
account or membership state before identity proof. Use the same error shape for
security filters and controller failures. Do not expose internal exception text.
