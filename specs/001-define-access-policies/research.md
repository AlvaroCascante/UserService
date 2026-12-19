# Card 004 · Phase 0 decisions

**Evidence boundary** — UserService at `d75be9e`, the current local PedalPal Android
and PedalPalStore checkouts, and the [clarified specification](spec.md). These are
source observations. No production settings or account data were inspected. Paths under
the service package below are relative to `src/main/java/com/quetoquenana/userservice/`.

## 1. Version the external behavior first

**Decision** — Use a versioned Markdown contract plus synthetic JSON cases. Keep existing
customer success formats. Label new routes, timing limits and error mappings as proposals.
A change to the document version does not by itself change existing endpoint paths.

**Rationale** — `controller/AuthController.java`, `dto/CompleteRegistrationResponse.java`
and `dto/TokenResponse.java` distinguish nested Firebase success from flat local and
renewal success. `src/test/java/com/quetoquenana/userservice/controller/AuthControllerTest.java`
and `security/AuthControllerSecurityTest.java` in that test package verify selected
delegation and web behavior. They do not establish a deployed client/server pair.

**Alternatives considered** — A universal envelope would break clients. Generating a
schema from today's controllers would omit future flows and decisions such as what
happens after a lost response. A separate hosted service would add release dependencies
to a review task.

### Source check at `d75be9e`

`pom.xml` targets Java 25, Spring Boot 3.5.6 and Firebase Admin 9.7.1.
`SecurityConfig` uses Basic for login and reset. The refresh chain validates a bearer
token with the refresh decoder. Firebase routes pass the filter chain, then
`AuthUserServiceImpl` extracts and verifies the bearer token. The controller requires
`X-Application-Name` on login, refresh and both Firebase routes. The two 200 replies
are flat, both Firebase 201 replies wrap `data.registration`, and both password
operations return 204 on success. See the [six observed routes](contracts/access.md#baseline-and-compatibility).
The selection and MFA routes, proposed time windows and deployment codes outside
development cannot be inferred from those signatures.

## 2. Separate identity, application and permissions

**Decision** — Key customer identity by Firebase project and UID. Keep the local
credential and person separate from application membership and the platform grant.
Use invitations plus independent account proof for linking. Deny on missing policy.
Treat `PEDSTORE` as the proposed example code and technician MFA as optional unless
required by policy or already enabled.

**Rationale** — `service/impl/ApplicationServiceImpl.java` currently reuses a username
matching an email and reads the first role mapping before checking emptiness. It can
raise the same missing-record error for app, role and customer. Neither an email nor
that error establishes eligibility. `service/impl/FirebaseAdminVerifier.java` makes
revocation and email checks configurable. Require both in the target decisions.
[Firebase ID token verification](https://firebase.google.com/docs/auth/admin/verify-id-tokens)
and [revocation checks](https://firebase.google.com/docs/auth/admin/manage-sessions)
describe distinct checks.

The development Flyway scripts V6–V10 represent users, applications, roles, mappings
and refresh records. V9 enforces uniqueness for a user and role ID, not an entire
person/application membership. V7 allows ten characters for a code. `R__test_data.sql`
seeds `USERSERVIC`. PedalPal Android supplies `PEDPAL`. PedalPalStore has no confirmed
transport code. Keep environment verification and ambiguous grant review in the migration.

**Alternatives considered** — Email-based auto-linking cannot prove ownership. Granting
a default role on each failed lookup could reinstate revoked access. A dedicated
TECHNICIAN grant for every ADMIN would outlive its source grant unless separately revoked.

## 3. Verify an administrator once, then select an application

**Decision** — Use a short-lived UserService verification reference limited to app
selection. Revalidate each target before issuing distinct credentials. Establish ADMIN
through SYSTEM appointment for every product, even one limited to Firebase customers.
The last active ADMIN check applies to concurrent removals. Count a valid acceptance
immediately, even if the replacement still needs MFA before they can act. Derived
technician rights end with ADMIN. An independent grant survives. Keep store assignment
checks in both cases. ADMIN logout invalidates the shared selector and closes the
selected session. Other open sessions stay active.

**Rationale** — The recorded clarifications override an earlier store-only interpretation.
`controller/ApplicationController.java` currently takes no administrator email or policy
in `dto/ApplicationCreateRequest.java`. Its existing direct role routes must respect the
same authority rules when enforcement ships. `config/SecurityConfig.java` also supports
Basic authentication outside login. Every protected operation must require the correct
authorization context. [OWASP authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
supports rechecking grants at the resource boundary. [RFC 8725 §3.12](https://www.rfc-editor.org/rfc/rfc8725.html#section-3.12)
informs separation between credential purposes.

**Alternatives considered** — One session with all permissions loses isolation.
Repeating password and MFA on every switch conflicts with the accepted user journey.
Reusing a consumed challenge for selection would conflate proof of identity with authority.

## 4. Keep recovery, MFA and errors distinct

**Decision** — Return the same public acknowledgement for all recovery emails. Replace
the legacy reset journey with one-use proof, preserve the password until confirmation,
limit verification attempts and require fresh MFA for sensitive changes. Adopt the
[model's example limits](data-model.md#verification-and-time) for reproducible boundary tests.
They are proposed policy parameters, independent of any authenticator technology.

**Rationale** — `service/impl/SecurityServiceImpl.java` currently sets a temporary password
and RESET before sending email. `exception/ControllerExceptionAdvice.java` uses numeric
codes and messages, including generic exception text in some responses. Define safe,
stable outcomes. Use [OWASP recovery guidance](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html),
[OWASP MFA guidance](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html)
and [NIST SP 800-63B on authenticators](https://pages.nist.gov/800-63-4/sp800-63b.html)
for one-use proofs and throttling. No standard dictates the proposed product timeouts.

**Alternatives considered** — Emailed temporary passwords prematurely disrupt existing
sessions. A full application token for a pending step would defeat the access decision.
Selecting a factor vendor is work for card 011.

## 5. Renew one session and protect the customer transition

**Decision** — Match the service's bearer refresh credential, application header, flat
reply and relative seconds. Preserve the existing expired-access signal separately
from terminal session expiry. Coordinate one renewal per client session. Consume each
refresh token once. Any reuse, even a concurrent duplicate, ends that session and
invalidates the replacement pair. A late success cannot reopen the session.

**Rationale** — `service/impl/TokenServiceImpl.java` issues a replacement but does not
consume the old credential or compare its stored application with the requested one.
The existing property files set different lifetimes. Always read the returned duration.
[RFC 9700 §4.14.2](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.14.2) informs
rotation and reuse handling. [RFC 7009 §2.2](https://www.rfc-editor.org/rfc/rfc7009.html#section-2.2)
informs repeated logout. The proposed API is a project contract.

In PedalPal Android, under `app/src/main/java/com/quetoquenana/and/`, inspect
`features/authentication/data/remote/api/AuthApi.kt`, `AuthRefreshApi.kt` in that folder,
`features/authentication/data/repository/AuthRepositoryImpl.kt` and
`core/network/TokenAuthenticator.kt`. Sign-in handles any 404 as a missing profile.
Renewal sends a body, expects wrapped registration data, saves a duration as an expiry
and clears tokens on non-success. Use the [paired examples](contracts/migration.md)
to test old and corrected interpretations. Current store client integration belongs to
cards 015–017.

**Alternatives considered** — Inferring the application from an unauthenticated body
breaks isolation. Changing every success shape simultaneously creates an avoidable
migration dependency. Clearing credentials for outages confuses failure with expiry.

All design questions for this documentation feature have a working decision. Deployment
codes, production timeouts and the last compatible build pair require environment evidence
before rollout. They are not claims about live systems.
