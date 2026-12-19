# Feature Specification: 004 — Define sign-in and registration policies for each application

**Feature Branch**: `feature/speckit`

**Created**: 2026-12-19

**Status**: Draft

**Input**: [Trello 004 — Define sign-in and registration policies for each application](https://trello.com/c/GgyxLvIv/4-004-define-sign-in-and-registration-policies-for-each-application)

A person can be a PedalPal customer and a PedalPalStore employee. Losing a job must end
staff access while leaving the person's customer account usable. Both products need a
consistent way to tell whether to sign someone in, ask for another step or stop.

Card 004 delivers a versioned access contract in UserService. It includes the role matrix,
state transitions, worked examples, acceptance cases and migration guide. The scenarios
below describe the decisions that reviewers must be able to make from that contract alone.

## Clarifications

### Session 2026-12-19

- Q: Should every application have an ADMIN account, even when the application only allows customers to sign in through Firebase? → A: Yes. Every application has an ADMIN who signs in separately through UserService using local credentials and mandatory MFA.
- Q: Should an application be allowed to have multiple administrators at the same time? → A: Yes. An application can have multiple ADMINs. Only SYSTEM may appoint or remove them.
- Q: Can the same person be both an ADMIN and a TECHNICIAN within the same application? → A: ADMIN automatically inherits all TECHNICIAN permissions in applications that support that role.
- Q: What should happen when SYSTEM wants to remove the last active ADMIN from an application? → A: Deny removal until another ADMIN is active in the same application. A pending invitation is insufficient.
- Q: How should an ADMIN who manages multiple applications select which application to administer? → A: Sign in once through UserService, choose an application and receive a separate session for it. Switch without signing in again while verification remains valid.

**Review follow-up**

- Q: When should a replacement administrator count toward the requirement to keep at least one active administrator? → A: Valid invitation acceptance alone counts. MFA is still required to administer the application.
- Q: If two requests use the same refresh token, what should happen to the session after the first request succeeds? → A: Any reuse ends that session, including the newly issued credentials. Require sign-in again and preserve unrelated sessions.
- Q: When an administrator signs out of one application, should they still be able to reopen it without signing in again? → A: No. Close that session and invalidate its shared selector. Other open sessions stay active. Require sign-in and MFA before the next application selection.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Register once and return as a customer (Priority: P1)

As a customer, I want to complete my profile only when it is missing, so I can return to
my account without registering again.

**Why this priority** — A mistaken registration prompt can create duplicate accounts or
offer access to someone who has been suspended.

**Independent Test** — Use fictional first-time and returning customers. For each example,
identify the next screen and count the profiles, memberships and sessions before and after.

**Acceptance Scenarios**

1. **T01** — **Given** a new verified PedalPal identity, **when** the customer signs in,
   **then** show Complete Profile without starting a session. Valid completion creates one
   profile and one USER membership and permits sign-in. Repeating completion creates no
   duplicate. Later sign-in goes directly to the account. Repeat for Google and verified
   email/password.
2. **T02** — **Given** an invalid, expired, revoked, disabled, unverified or wrong-project
   identity, **when** someone signs in or registers, **then** reject the attempt without
   creating a profile, granting staff access or offering profile completion.
3. **T03** — **Given** local credentials for PedalPal customer access or Firebase credentials
   for staff, administrator or platform access, **when** someone signs in or registers
   publicly, **then** deny access and enrollment. With valid credentials, repeat
   application sign-in, registration, selection and renewal for a missing, blank, unknown
   or inactive application and for each missing policy. Deny every attempt without
   switching applications. Initial administrator verification alone grants no app access.

---

### User Story 2 - Grant and use only authorized staff access (Priority: P1)

As an operator, I want to appoint the right administrator. As an employee, I want to
activate my own invitation and use only the permissions granted for that application.

**Why this priority** — An invitation or a customer account alone cannot establish the
right to administer an application or work with store records.

**Independent Test** — Start with a platform operator, two applications and an invited
employee. Use the matrix to predict who can grant each role and when a session can begin.
Give one administrator access to both applications and check what each session permits.

**Acceptance Scenarios**

1. **T04** — **Given** a SYSTEM operator with fresh multi-factor authentication (MFA),
   **when** they create a valid application, **then** create the application, its configured
   roles and exactly one pending ADMIN invitation together. Invalid administrator email,
   duplicate code, missing policy or unauthorized caller leaves none of these changes.
   Repeat with Firebase-only customer sign-in. After activation, the appointed ADMIN
   can administer PedalPal through UserService with local credentials and MFA. Those
   credentials cannot start a customer session. Firebase sign-in cannot grant ADMIN.
   If SYSTEM tries to remove the sole active ADMIN, deny the request without changing
   access, even if a successor has a pending invitation. Once the successor accepts,
   SYSTEM can remove the first ADMIN even before the successor enrolls in MFA.
   The successor cannot administer the app until MFA and application selection succeed.
   Removing one ADMIN ends that person's administrative and inherited permissions in
   that app. The other ADMIN retains their grant.
   Repeat with a technician who had a separate active grant before promotion. That grant
   survives ADMIN removal. Inherited rights alone never become a separate technician grant.
   An ADMIN cannot appoint or remove an ADMIN, grant SYSTEM, manage an app without
   a grant or elevate themselves.
   A TECHNICIAN alone cannot manage memberships. In PedalPalStore, an ADMIN who has
   completed MFA can perform technician work at an assigned location without a separate
   TECHNICIAN grant. The same action at an unassigned location fails. In PedalPal,
   where TECHNICIAN is unavailable, ADMIN gains no technician permissions.
2. **T05** — **Given** a pending technician invitation, **when** the recipient proves
   control of the invited address and accepts, **then** activate exactly one membership,
   even for simultaneous acceptances. New staff set a password. Existing local users
   confirm their credentials and keep their password. Used, expired, cancelled, superseded
   and wrong-application invitations cannot activate access. Compare successful ADMIN
   and TECHNICIAN acceptance in the same app. The response directs each recipient
   to the correct sign-in flow without using email, app code or invitation text.
3. **T06** — **Given** eligible staff or administrators with valid credentials, **when** they sign in,
   **then** an unenrolled ADMIN or SYSTEM operator must enroll and verify, and an enrolled
   operator must verify before gaining access. An ADMIN must complete MFA even for
   technician work. A technician signing in solely as TECHNICIAN may proceed directly
   if MFA is optional and they have not enabled it. Otherwise they must verify.
   Valid proof completes the step once. Invalid, expired, reused or mismatched proof fails.
   Promotion to ADMIN requires MFA before new privileges apply. Stale proof cannot authorize
   a sensitive change. If the membership is revoked while verification is pending,
   even valid proof yields no session.

   **T06 variation — Switching applications.** After one local sign-in and MFA check,
   an ADMIN of PedalPal and PedalPalStore sees both choices and has no application
   session yet. Selecting PedalPal grants access only to PedalPal. Switching to
   PedalPalStore while verification remains valid creates a separate session without
   another sign-in or MFA prompt. Neither session can access the other application.
   Repeat with expired verification and require renewed verification before switching.
   With two apps supporting the same operation, try each session against both apps.
   Allow its own app and deny the other in both directions without changing either grant.
4. **T07** — **Given** a globally inactive or blocked account, or an absent, suspended,
   revoked or roleless staff membership, **when** sign-in or renewal is requested,
   **then** deny access without an unexpected failure. Wrong passwords and unknown
   accounts give the same response. A verified, eligible pending member is directed to
   activation without receiving a session.
5. **T08** — **Given** a customer invited as a technician, **when** the email addresses
   match, **then** refuse automatic linking. With proof of both identities, the same person
   can hold independent USER and TECHNICIAN sessions. Revoking staff access ends that
   membership's sessions and pending invitations. Customer and other app access remain intact.

---

### User Story 3 - Keep existing customers signed in during the transition (Priority: P1)

As an existing customer, I want the new policies to preserve my account and keep my
session usable when the apps change.

**Why this priority** — The current customer app and UserService disagree on how to
renew a session. Both teams need a compatible transition before enabling staff access.

**Independent Test** — Walk through the existing customer examples and the corrected
renewal example with a fixed clock. Identify when to renew and how to roll back safely.

**Acceptance Scenarios**

1. **T12** — **Given** the current PedalPal sign-in and registration examples, **when**
   the proposed contract is applied, **then** existing customers can still read their
   profile and session details. Compare the current Android renewal request and expected
   reply with what UserService accepts and returns. Show why the two disagree and which
   example both teams should adopt. A lifetime of 3,600 seconds received at 10:00 expires
   at 11:00 in the same time zone. A renewal without a verified application context fails.

---

### User Story 4 - Recover access and manage one session at a time (Priority: P2)

As someone who uses both products, I want to recover staff access, retry an outage or
sign out without losing unrelated sessions.

**Why this priority** — Recovery and renewal depend on the access rules above. Both
must preserve the same separation of identities after the first sign-in.

**Independent Test** — Start with a customer session and two local sessions. Compare
which sessions remain usable after recovery, competing renewals, an outage and logout.

**Acceptance Scenarios**

1. **T09** — **Given** known, unknown and Firebase-only addresses, **when** recovery is
   requested, **then** the public acknowledgement is identical. Only eligible local
   accounts can complete a reset. Expired or reused links fail. Excess attempts trigger
   retry guidance. A successful reset ends prior local sessions and invalidates outstanding
   reset links. Legacy RESET directs verified users to local recovery while customer
   sign-in remains available. Accept valid backup proof for factor recovery and reject
   invalid proof. Neither path restores suspended access, waives required MFA or changes
   customer credentials.
2. **T10** — **Given** an active session, **when** two renewals use the same valid
   credential at once, **then** exactly one issues a replacement. The second use ends
   that session immediately, including the replacement access and refresh credentials.
   Require sign-in again even if the successful response arrives last. Reject malformed
   or expired credentials, the wrong credential type and a different application.
   Separately, after switching apps in T06, sign out of the second app twice. Further
   renewal there fails. The shared selector cannot reopen either app, even before its
   original expiry. Require a new sign-in and MFA to select again. The first app's
   existing session can still renew.
3. **T11** — **Given** a returning customer, **when** service is temporarily unavailable,
   **then** offer retry and preserve the session without opening registration. Confirmed
   expiry clears only that session and prompts sign-in.

### Edge Cases

- A suspended or revoked customer with an incomplete profile receives a denial. A missing
  profile never overrides a restriction.
- If a grant changes during verification, evaluate the current grant before issuing
  access. Losing the last permitted role stops sign-in or renewal.
- If an ADMIN grant is revoked after the application list is shown, deny selection of
  that application. Do not issue a new session or disrupt access to another application.
  If no eligible applications remain, return ACCESS_DENIED.
- If two active administrators are the only ones in an app and SYSTEM requests both
  removals concurrently, at most one removal may succeed. The other must be denied
  if it would leave no active ADMIN.
- A resent invitation invalidates the earlier link. Cancelling an invitation leaves
  unrelated memberships intact.
- A password reset request alone leaves the current password and sessions usable.
  A globally blocked account stays blocked even after a valid recovery step.

## Requirements *(mandatory)*

### Functional Requirements

The following requirements govern the published contract. Each example must distinguish
current behavior from the target behavior where they differ.

**FR-001 — Decide access for one application.** The contract MUST separate sign-in from
enrollment. Before issuing or renewing application access, require an exact active
application code, both policies, a method allowed for the requested type of access,
a verified identity, an active account, an active membership or platform grant and at
least one active permitted role. Ignore roles claimed by the
caller. Never infer an application from unverified input. Incomplete or denied flows
receive zero access or refresh tokens.

| Application and code | Role | Sign-in and verification | Enrollment and authority |
| --- | --- | --- | --- |
| PedalPal · `PEDPAL` | USER | Firebase only, using Google or verified email/password | Eligible customers complete a public profile. Only USER is assigned. |
| PedalPalStore · `PEDSTORE` (proposed) | TECHNICIAN | Local email/password, MFA according to policy | Invited by an active ADMIN of that app. Cannot manage memberships. |
| Every application, including PedalPal and PedalPalStore | ADMIN | Separate sign-in through UserService with local credentials and mandatory MFA | Only SYSTEM may appoint or remove administrators. Each ADMIN inherits all TECHNICIAN permissions where that role exists. |
| Platform · `USERSERVIC` | SYSTEM | Local credentials and mandatory MFA | Provisioned platform operator. No public or application-level SYSTEM grant. |

The application's end-user sign-in policy does not govern administrator sign-in.
An ADMIN signs in through UserService with local credentials and MFA before choosing
an application. Show only active applications with complete policies and a current,
active ADMIN grant for that person. Verification alone permits selection only. Recheck
the selected application and grant on every selection or switch. Issue a separate
session limited to the selected application. Never combine grants across applications.

Where an application supports TECHNICIAN, every active ADMIN automatically inherits
all TECHNICIAN permissions in that application without a separate invitation, role
assignment or session. The same store and location assignment rules apply to both roles.
ADMIN grants neither USER nor SYSTEM access. SYSTEM alone grants no store record access.

**FR-002 — Identify eligible customers.** The contract MUST require verification of the
Firebase project, unique user identifier (UID), verified email, validity and revocation status.
Only a verified, eligible customer missing a profile may complete one. The example must
include the person's identification number, first and last names and optional nickname.
Returning customers retain their original profile and membership.

**FR-003 — Control enrollment and membership.** The contract MUST require a name,
unique code, separate sign-in and enrollment policies and a valid administrator email
for every new application, including those with Firebase-only customer access. SYSTEM
must designate the first ADMIN at creation. Only SYSTEM may appoint additional ADMINs
or remove an ADMIN. Each grant is independent and scoped to one application. Appointing
another ADMIN preserves existing grants. Each ADMIN invitation grants no privileges
until activation and successful MFA. Invitations are single-use and bound to address, app and role.
Linking requires independent proof of the existing identity. An active ADMIN may invite,
resend, cancel, suspend, reinstate or revoke technicians only in an application they
administer that supports the TECHNICIAN role.

SYSTEM may remove an active ADMIN only if another active ADMIN will remain in the same
application. Valid acceptance makes the grant ACTIVE immediately for this count. No MFA
check or first session is needed to count it. A pending invitation, a suspended or revoked
grant, or an administrator of another application cannot satisfy this rule. A denied
removal leaves grants and sessions unchanged. A successful removal immediately ends
permissions inherited from that grant.
Recalculate access from any remaining active grants. Promotion preserves a separately
assigned TECHNICIAN grant. Removing ADMIN never creates, revives or revokes that
independent grant. Require a valid staff session for any remaining technician access.

| Starting state | Event | Expected effect |
| --- | --- | --- |
| No membership | Authorized invitation | PENDING, no access |
| PENDING | Valid acceptance | ACTIVE, subject to all sign-in checks |
| PENDING | Cancellation or expiry | Invitation unusable, no access |
| ACTIVE | Suspension | SUSPENDED, no access until authorized reinstatement |
| SUSPENDED | Authorized reinstatement | ACTIVE, subject to current checks |
| ACTIVE, sole active ADMIN | Attempted ADMIN removal | Denied, ADMIN remains active |
| ACTIVE or SUSPENDED | Permitted revocation | REVOKED, related sessions and pending links invalidated |
| REVOKED | Authorized new invitation | PENDING, fresh acceptance required |

**FR-004 — Protect verification and recovery.** The contract MUST cover first enrollment,
verification, backup recovery, recovery requests and reset confirmation with an expiring
single-use link and a new password. Define challenge validity, retry limits and fresh
verification for sensitive changes such as appointing or removing an administrator.
Each challenge is single-use and limited to its person, application and operation.
While UserService sign-in and MFA verification remain valid, an ADMIN can switch
applications without repeating either check. Require sign-in and MFA again when the
selector expires or an ADMIN signs out of a session created with it. Switching does
not waive fresh verification for sensitive changes.
Recovery and promotion preserve all required checks. Global INACTIVE or BLOCKED prevents
access everywhere. Legacy RESET requires local recovery only.

**FR-005 — Keep sessions independent.** Each session MUST identify the person, application,
membership or platform grant, sign-in method and intended service. Renewal must recheck
current roles and access, replace the renewal credential once and express the remaining
access lifetime as a positive number of seconds from receipt. Successful local sign-in
and renewal must supply both access and renewal credentials in the same format.
Administrator sign-in supplies application credentials only after successful selection.
Switching applications cannot repurpose another application's access or renewal
credentials. Any reuse of a consumed refresh token, including a concurrent duplicate,
ends its entire session and invalidates all successors. Return SESSION_EXPIRED and
require sign-in again. The client must never restore that session from a late response.
Keep unrelated sessions intact. Logout closes only the selected session. For an ADMIN
it also invalidates the selector used to create that session. Other sessions from the
same selector remain usable. Repeating logout has no further effect.

**FR-006 — State the next action.** Both client teams MUST be able to choose a single
action from the outcome and any supplied next step without reading localized messages.
Before identity proof, responses must conceal account existence and membership status.

| Outcome | Client action |
| --- | --- |
| APPLICATION_SELECTION_REQUIRED | Show eligible applications and wait for the verified ADMIN to choose one. |
| REAUTH_REQUIRED | Repeat sign-in and MFA for newly elevated access or an unusable selector. Discard any invalid selector. |
| PROFILE_REQUIRED | Open Complete Profile for an eligible customer only. |
| ACTIVATION_REQUIRED | Continue a verified pending invitation. |
| ACTIVATED | Follow the returned next step, ADMIN_SIGN_IN or STAFF_SIGN_IN. No session is issued. |
| RESET_REQUIRED | Start local password recovery. |
| MFA_REQUIRED | Follow the indicated enrollment or verification step with its limited reference and expiry. |
| INVALID_CREDENTIALS | Offer another sign-in attempt. |
| ACCESS_DENIED | Stop the requested operation without enrolling the user. |
| SESSION_EXPIRED | Clear the affected session and request sign-in. |
| TEMPORARY_FAILURE | Preserve the session and offer retry. |

Examples must also distinguish invalid input, unusable links, failed challenges and
limited attempts, indicating whether to correct input, request a new link, retry or wait.

**FR-007 — Publish reviewable examples.** The versioned contract MUST cover customer
sign-in and registration, local staff sign-in, separate administrator sign-in through
UserService, application selection and switching, activation, MFA enrollment, verification
and backup recovery, password recovery and confirmation, renewal and logout. For each,
document how to request it, application selection, proof, mandatory and optional inputs,
response status, stable outcome and next action. Preserve the exact existing formats
and transition requirements identified under “API contract to publish” in card 004.
Show the change from the existing password reset process to single-use recovery links.

Use synthetic requests and responses. For T01–T12 record the starting state, request,
response, client action, credentials issued and resulting state. Vary each alternative
independently. Include allowed and denied examples for each applicable role and operation.

**FR-008 — Define a reversible transition.** The guide MUST sequence the following steps.

1. Inventory application codes and grants per environment. Flag ambiguous assignments
   for review. Configure both policies before enforcement. Correct the platform examples
   in Postman to use the seeded code `USERSERVIC` in place of the display name.
2. Preserve customer sign-in and registration responses. Document the Android changes
   for renewal and profile routing in card 013. Show the current and corrected examples
   side by side. Reserve the legacy missing-profile signal for eligible customers only.
3. Document how to restore the last compatible client and service pair or disable staff
   access independently. At publication record the verified pair or explicitly record
   missing evidence for card 019. Before promotion, card 019 must verify the pair and
   rehearse rollback. Validate returning customers before enabling staff access.

### Key Entities *(include if feature involves data)*

- **Person and identities** — One individual can own a verified customer identity and a
  separate local credential. A matching email establishes neither ownership nor access.
- **Application and policies** — Every application has a unique code, an active state,
  end-user sign-in and enrollment policies, and one or more designated administrators
  who sign in separately through UserService.
- **Membership or platform grant** — The relationship records who granted which roles,
  their scope and current state. Inherited permissions follow the active ADMIN grant.
  A platform grant is independent of app memberships.
- **Invitation, challenge and recovery link** — Limited proofs for a particular recipient
  and purpose. Each has an expiry and a record of use or invalidation.
- **Administrator verification** — A completed UserService sign-in and MFA check with
  a time-limited selector. It permits selection of an eligible application until
  expiry or logout from any session created with it.
- **Application session** — Access for one person in one application, with its own
  permissions, lifetime and renewal status.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001** — Reviewers can trace all 12 scenario groups and every listed variation to a
  complete example. Every denied or unfinished example grants zero application sessions.
- **SC-002** — Both client teams independently choose the expected action for every
  applicable example with the message text hidden. No denial or outage opens registration.
- **SC-003** — All four roles have explicit enrollment, sign-in and authority rules.
  Reviewing the dual-identity case shows zero changes to customer access after staff
  revocation or local password recovery. In an app with TECHNICIAN, an ADMIN can perform
  every technician action within the same assigned scope and none outside it.
- **SC-004** — Reviewers identify exactly one membership after competing acceptances
  and exactly one replacement issued during competing renewals. After reuse, zero
  credentials from the affected session remain valid. After ADMIN logout, the shared selector
  permits zero new selections. Every other open session remains usable, even after
  repeated logout. Removing one of two administrators leaves the other
  administrator's access unchanged. No successful removal leaves an application with
  zero active administrators, even under concurrent requests. Count accepted active
  grants before MFA enrollment. An accepted but unverified successor has zero app sessions.
- **SC-005** — Using the guide alone, reviewers can reproduce the one-hour expiry
  calculation, identify the compatible customer experience and describe both rollback
  options before staff access is enabled. An unverified build pair must be clearly
  marked as blocking deployment, even when contract review has passed.
- **SC-006** — In the two-application example, reviewers count one sign-in, one MFA
  check, zero application sessions before selection and two distinct sessions after
  selecting both applications in turn while verification is valid. Neither session
  grants access to the other application. For one operation supported by both apps,
  both matching requests succeed and both cross-application requests fail.

## Assumptions

- `PEDPAL` comes from the existing customer app and `USERSERVIC` from development setup.
  `PEDSTORE` is proposed. Environment owners verify all codes before enforcement.
- Technician MFA is optional unless the application requires it. A technician who has
  opted in must verify at sign-in. Privileged roles always require MFA.
- The current Android renewal example supplies a credential without the required
  application context, expects a nested registration reply and treats a duration as
  an absolute expiry. The corrected example must supply the application explicitly,
  use the renewal credential as proof and read the returned credentials and lifetime
  directly. The customer sign-in and registration formats remain unchanged.
- This feature depends on the existing customer examples, environment inventory and
  both client teams' review. Cards 005–012 and 018 cover service implementation,
  013–017 cover clients and store authorization, and 019 covers deployed verification.
  Card 020 provides background on MFA design. This specification covers the contract
  and review examples only.
