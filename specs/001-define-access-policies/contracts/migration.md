# Card 004 · Compatibility and migration guide

Contract `1.0.0-draft`. This sequence describes the rollout that later cards must
rehearse. Use [the examples](examples.json) offline before selecting any build.
No deployed build pair has been verified by this planning exercise.

## What must keep working

| Client behavior | Baseline | Corrected interpretation |
| --- | --- | --- |
| Firebase login and registration | 201, `data.registration.user` and `data.registration.tokenResponse` | Preserve both paths, user UUID, non-null required strings and relative expiry. Check `T12-login` and `T12-registration`. |
| Missing profile | Android treats a login 404 as profile completion | Narrow server-side 404 to verified eligible customers first. Updated clients require PROFILE_REQUIRED on that operation. Outages and blocked accounts never open registration. |
| Renewal request | Android sends a JSON body alone. See `T12-body-only`. | Send bearer refresh credential plus the exact application header. No body. A body cannot establish the app. |
| Renewal response | Android reads a nested registration reply. See `legacyAndroidExpectation` in the fixture file. | Read the three top-level fields in `T12-corrected`. Keep the existing profile and replace both credentials together. |
| Expiry | The client stores the duration as an absolute time. | Compute `expiresAtMillis = receivedAtMillis + 1000 × expiresIn` for both customer entry and renewal. 10:00 UTC plus 3,600 seconds is 11:00 UTC. |
| Error recovery | A failed renewal can clear local tokens. | Renew once on access expiry. Clear only the affected session on confirmed expiry. Preserve credentials for a temporary failure. |
| Staff onboarding | Application creation lacks policy and invitation fields. Direct role operations exist. | Coordinate new creation requirements with operators. Retire or constrain direct grant paths before enabling invitations. |
| Password recovery | Basic reset and temporary password email | Introduce single-use links and generic responses, migrate RESET users, then retire the legacy path after adoption. Never let either path bypass MFA. |

The existing body-only call and the corrected request below illustrate a known mismatch.
The first yields 401 INVALID_CREDENTIALS. In `T03-missing-refresh`, add only bearer
proof and drop the body. This isolates a missing application header and yields
400 INVALID_INPUT. The corrected exchange supplies both headers.

```http
POST /api/auth/refresh
Content-Type: application/json

{"refreshToken":"demo-renew-1"}
```

The corrected request has no body.

```http
POST /api/auth/refresh
X-Application-Name: PEDPAL
Authorization: Bearer demo-renew-1
```

Expected HTTP 200 response, with synthetic values only.

```json
{"accessToken":"demo-access-renewed","refreshToken":"demo-renew-2","expiresIn":3600}
```

## Sequence and evidence

1. **Publish the reviewed contract (004).** Record its version and which client builds
   were reviewed, when known. In `review.md`, record the client and service build IDs
   with evidence, or “Unverified — card 019” if unavailable. A documented rollback
   procedure and completed client decision reviews permit contract publication.
   Unverified compatibility blocks deployment until step 5.
   Inventory app codes and grant owners per environment. Compare platform
   requests in `postman/collections/5067618-c35b4642-a970-494c-92aa-8e6ba4adfd1c.json`
   with the verified code. In development replace the display name `UserService` with
   `USERSERVIC` in the login, reset, forgot-password and change-password examples.
   Verify `PEDSTORE` and the technician policy before treating them as live.
2. **Prepare server compatibility (005, 006, 012, 018).** Reconcile user IDs, Firebase
   project and UID, credentials, grants and pending resets. Flag ambiguous matches for
   manual review. Do not merge by email. Configure both policies and identify the first
   administrator per managed app. Preserve the two Firebase envelopes, separate profile
   eligibility from denial and ensure error responses contain no secrets. Prepare
   rotation while coordinating client support before enforcing it. No anonymous fallback.
3. **Update customer Android (013).** Validate the corrected request, reply, renewal
   coordination, expiry calculation, explicit registration routing and account isolation.
   Simulate both response orders when a refresh token is reused. Confirm that
   SESSION_EXPIRED always wins, including when the successful reply arrives last.
   Verify the supported old and new builds against the candidate server. If an older
   client cannot renew, document the supported upgrade or verified Firebase re-entry
   route before rollout. Do not claim existing body-only renewal works.
4. **Enable staff entry separately (007–011, 014–017).** Verify SYSTEM onboarding,
   first and additional ADMIN invitations, sole-ADMIN protection, MFA and recovery,
   application selection, technician permissions and location restrictions. Confirm
   existing customers can sign in, renew, restore and sign out first.
5. **Prove rollout (019).** The release owner must verify the client and service pair
   and rehearse rollback before promotion. In development and staging, record client versions, service
   revision, contract version, policy snapshot, redacted case results, rollback owner
   and evidence for all supported combinations. The most recent pair that passed
   customer entry, renewal, restoration and isolation is the rollback candidate. Label
   it with actual build IDs before promotion. A source revision alone is insufficient.

## Rollback decisions

- **Staff-specific failure** — Disable staff onboarding and staff session issuance or
  renewal for the affected product. End affected staff sessions. Keep customer login,
  customer sessions and platform recovery available. Retest T01, T08, T11 and T12.
- **Customer regression** — Halt promotion. Restore the recorded compatible service and
  policy snapshot for the supported installed client builds. Pause client distribution
  and use the previously verified client release where possible. Preserve identity and
  grant history and all revocations. Never reactivate spent links or refresh credentials.
  Re-run the customer checks. If the pair has no evidence, keep the rollout paused.

A cross-application grant, token on an incomplete flow, or loss of the sole ADMIN is a
release blocker. Stop the affected operation immediately and verify containment before
resuming. Staff rollback must never disable an unrelated customer's access.
