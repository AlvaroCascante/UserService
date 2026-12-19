# Access contract v1 · Logical model

These are business concepts for the examples in [contracts/](contracts/access.md).
They describe observable constraints, independent of how other cards persist them.

## Identities and grants

| Entity | Fields and relationships | Constraints |
| --- | --- | --- |
| Person and account | personId, userId, globalState, optional customer profile | Preserve existing IDs. INACTIVE or BLOCKED overrides every session and enrollment path. |
| Customer identity | project, uid, personId, provider, verifiedEmail, disabled, revoked | A (project, UID) belongs to one person. Only verified Google or verified email/password for the configured project is eligible. |
| Customer profile | personId, idNumber, name, lastname, nickname | One profile per person. First three input fields are required. Resolve optional nickname to a non-null string for the legacy response. |
| Local credential | credentialId, personId, username, status, MFA enrollment | One credential can serve several grants. RESET requires local recovery and leaves Firebase independent. Never infer identity ownership from username or email. |
| Application | applicationId, name, code, active, signInPolicy, enrollmentPolicy, technicianMfa, supportedRoles | Name and exact code unique, code 1–10 characters. Require both policies. Administrator sign-in is separate from customer policy. |
| Membership | personId, applicationId, state, grants | One current membership per person and app. Resolve roles only from active grants for the requested context. |
| Role grant | grantId, membership, role, grantedBy, state, grantedAt, endedAt | One current grant per membership and explicit role. Inherited permissions are derived. Removing a role leaves independent grants intact. |
| Platform grant | userId, SYSTEM, state, grantor | Provisioned independently. Cannot be granted by an application role or public registration. |
| Invitation | invitationId, invitedEmail, applicationId, role, inviter, expiry, status, proof reference | One usable invitation per address, app and role. Resend supersedes prior proof. Verify the address and separately prove ownership before linking existing identities. |
| Location assignment | personId, storeId, locationId, validity | Owned by PedalPalService. A role permits an action only within the person's current assignment. |

Resolve the proven identity, account, application, membership and individual grant
in order. A platform grant serves only its platform context. A profile or credential
alone cannot satisfy an application grant. Global blocks override all grants.
A grant-level restriction affects only the corresponding rights.

For customer entry, resolve the configured project and UID before profile lookup.
Conflicting ownership stops both entry paths for review. With a new eligible identity,
validate `person.idNumber`, `person.name` and `person.lastname` together. An omitted
`nickname` becomes an empty string in the example reply. A retry by the verified
owner leaves the original profile and USER grant intact.

### Role decisions

| Context | Entry | Authority | Explicit exclusions |
| --- | --- | --- | --- |
| PedalPal `PEDPAL` · USER | Verified Firebase, public profile completion | Own customer account | No staff, platform or administration rights |
| PedalPalStore `PEDSTORE` · TECHNICIAN | Invited, local password, MFA when enabled or required | Technician actions at assigned locations | No membership management |
| Every managed application · ADMIN | SYSTEM appointment, UserService local sign-in, MFA, application selection | Multiple ADMINs allowed. Manage technicians only in own app. Inherit every technician permission where supported, in the same session and assigned locations. | No appointment/removal of ADMINs, no SYSTEM, no implied USER, no unrestricted store access |
| Platform `USERSERVIC` · SYSTEM | Provisioned local operator, MFA | Create applications, appoint and remove ADMINs with fresh proof | No automatic store record access or public enrollment |

An account with ADMIN cannot avoid required MFA through its inherited technician rights.
UserService authenticates the platform operator separately from the role being granted.
`PEDSTORE` and optional technician MFA are planning assumptions. Verify deployment codes
before enforcement. The authority matrix applies to managed products independently of
the platform's own SYSTEM bootstrap.

## Transitions and invariants

| Start | Event and condition | End and observable effect |
| --- | --- | --- |
| Unregistered | Eligible Firebase identity, profile absent | PROFILE_REQUIRED. No grant or session yet. |
| Eligible | Complete valid profile | One profile and USER grant. Repeated completion for the same identity creates no duplicate. Conflicting ownership requires review. |
| No application | SYSTEM submits valid app, both policies and adminEmail | Application, configured roles and exactly one pending ADMIN invitation appear together. Failure leaves none. |
| No grant or revoked | Authorized invitation | PENDING. No access. Delivery retry creates no duplicate. |
| Pending invitation | Expiry, cancellation or resend | Original proof unusable. Only resend creates a replacement. |
| PENDING | Single valid acceptance with identity proof | ACTIVE once, even under contention. Set a new local password or authenticate an existing credential without replacing it. No session until sign-in checks pass. |
| ACTIVE | Authorized suspension | SUSPENDED. Block usage and renewal for the affected grant. Reinstatement requires an authorized action. |
| SUSPENDED | Authorized reinstatement | ACTIVE. Recheck access before issuing a new session. |
| ACTIVE or SUSPENDED | Permitted revocation | REVOKED. End related sessions, inherited rights and pending links. Rejoining needs a new invitation. |
| Last active ADMIN | Removal by SYSTEM | Refused. The count after each successful removal must be at least one active ADMIN in that app, including concurrent requests. Pending, suspended, revoked and other-app grants do not count. |
| Local recovery pending | Valid one-use link and new password | Change password, invalidate outstanding reset links and all prior local sessions and verification references. Preserve Firebase access, grants, suspensions and MFA. |

Check code length inclusively from 1 to 10 and reject whitespace-only codes.
Duplicate names and duplicate codes are distinct conflicts. Validate all inputs and
authority before creating any roles or invitation. Delivery follows creation.
A failed delivery leaves one pending grant. Resend replaces the proof, never the
grant. Rejoining after revocation needs a new invitation and fresh address proof.

A new application may await its first activation. A valid ADMIN acceptance immediately
counts as an ACTIVE grant for the last-administrator check, even before the first MFA
check. The replacement can administer the app only after MFA and selection. The outgoing
administrator can therefore lose access before the replacement can use theirs.

Promotion adds an ADMIN grant without changing an explicit TECHNICIAN grant. Removing
ADMIN ends inherited permissions. A remaining active technician grant permits staff
sign-in subject to its own checks. An inactive or absent technician grant stays that way.
Membership state cannot silently reactivate a revoked role. Never use a missing or empty
role list to start registration.

## Verification and time

Proposed v1 test parameters, measured in seconds from issuance. Expiry is exclusive.
A credential valid until 10:05:00 fails at exactly 10:05:00. A security decision can
invalidate it earlier. Test just before expiry, at expiry and after consumption.

| Object | Binding and proposed lifetime | Rules |
| --- | --- | --- |
| Invitation proof | Email, role and application, 86,400 s | Single use. Never return it in administrator lists. |
| Password reset proof | Local credential and recovery purpose, 900 s | Single use. Request alone changes nothing about the current login. |
| MFA challenge | challengeId, subject, sign-in context, purpose, nextStep, expiresAt, attempts, consumedAt, 300 s | One successful verification. Different app, purpose or subject fails. Five failed attempts per subject in 900 s across challenges trigger a wait. |
| Backup proof | Credential, recovery purpose, unused state | Single use. Authorizes factor replacement only. Enroll and verify again before access. |
| Administrator verification | selectionRef, person, verifiedAt, expiresAt, 900 s absolute | Reusable solely to select eligible apps. No application rights. Switching does not extend validity. Expiry or logout from a linked session requires local sign-in and MFA before the next selection. |
| Sensitive action proof | Operator, exact action and target, verifiedAt, 300 s maximum | Fresh MFA, consumed once. Never substitute a selection reference or a session refresh. |
| Application session | sessionId, userId, app, grant, method, intended service, current roles, verification time, expiry, renewal family | One app per session. Server supplies positive relative access lifetime. The 3,600 s example is illustrative. |

Reset requests and unsuccessful confirmations preserve existing sessions. A valid
link still works at 899 seconds. At 900 seconds or after consumption it fails.
Confirmation invalidates local verification references as well as sessions. Consuming
a backup code permits replacement enrollment once. Neither an unused nor a spent
code alone authorizes a session.

Count failed attempts across challenges for the same subject. In these examples
the sixth attempt waits after five failures in a rolling 900-second window.
A consumed action proof cannot authorize a second mutation. Challenge the authorized
operator again. At 299 seconds verification can succeed, at 300 it fails. A selection
at 899 seconds never moves the original 900-second deadline.

## Decision order

1. Resolve the requested operation. Initial ADMIN verification uses UserService as the
   context. Only authenticated selection supplies a managed app. Every app operation
   requires an exact active code, both policies and an allowed method.
2. Validate proof and account status before disclosing membership or profile state.
   Reject ambiguous ownership. An unavailable verifier yields a retry, never a grant.
3. Resolve the current grant. Only first-time eligible customers can complete a missing
   profile. Recognize verified pending invitations and local RESET separately. Deny
   absent restricted memberships, empty roles, suspensions and revocations.
4. Require appropriate MFA. For ADMIN list eligible choices only after verification.
   Recheck current account, app, policies and grant on selection and every switch.
   No choice grants rights across apps. No eligible choices means ACCESS_DENIED.
5. Issue or renew only after a final check. Never elevate on refresh without required
   proof. A changed grant can reduce permissions. Session termination affects only the
   selected session unless the grant or local credential itself was invalidated.

Each ADMIN session retains its link to the verification that created it. On logout,
close that session and invalidate its selector. Repeating logout has no further effect.
An invalid selector cannot create a session in any app. Other open sessions, including
those created through the same verification, can still renew under their own grants.

On renewal intersect the prior authorization with current grants and assignments.
Remove lost roles immediately. With no permitted role left, refuse renewal. Keep an
independent customer session intact. A timeout after dispatch leaves consumption
unknown. Reconcile or sign in again without retrying that credential.

Renewal consumes the current credential once. Of two concurrent attempts only one can
issue a replacement. Any reuse, including a concurrent duplicate, ends that session.
All of its access and refresh credentials, including the successor pair, immediately
become invalid. Preserve unrelated sessions. A late reply cannot restore access. Revocation
must also block sensitive uses of previously issued access credentials. Expiry alone
cannot enforce immediate grant removal.
