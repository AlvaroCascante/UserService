# UserService Postman examples

Store sanitized collection and environment exports here. Keep credentials in private
local variables. Check the destination environment before sending any request. Never
send the synthetic proofs in the [offline examples](../specs/001-define-access-policies/contracts/examples.json).

In development the platform code is `USERSERVIC`. Login, Reset, Forgot Password and
Change Password use it in `X-Application-Name`. `UserService` is the display name.
The current reset and forgot-password routes do not require the header. Verify codes
in each environment. `PEDSTORE` remains a proposed example.

- The existing Basic-authenticated `POST /api/auth/reset` accepts a new password.
  The draft `POST /api/auth/reset/confirm` requires a one-use recovery proof.
- Android's body-only refresh is a negative example. Send the refresh credential
  as bearer proof and the exact application header with no body. Read the flat
  response and add the lifetime in seconds to the time of receipt.

See the [migration guide](../specs/001-define-access-policies/contracts/migration.md)
for the proposed transition and rollback checks.
