# RFT Passport Partner Verification v1

Base URL: `https://riftapp.click/api`. Routes below are relative to that base and are derived from the supplied application source; deployment availability is not asserted.

| Method | Path | Authentication |
|---|---|---|
| GET | `/partner/v1/passport/contract` | None |
| GET | `/passport/credential/jwks.json` | None |
| POST | `/partner/v1/passport/verify` | `X-RFT-Partner-Key` |

Verification accepts JSON with `credential` (signed bearer credential) and `policy` (object). Partner access must be provisioned by RIFT for `passport:verify`.

## Policy fields

| Field | Default |
|---|---|
| min_score | 0 |
| min_tier | UNVERIFIED |
| require_verified | false |
| require_wallet_connected | false |
| min_rft_tenure_days | 0 |
| min_active_days | 0 |
| min_missions_completed | 0 |
| min_qualified_referrals | 0 |

The server normalizes policies. Consult the machine-readable contract for supported values. `valid` indicates online credential validity; `eligible` indicates that a valid credential meets the policy. Other response fields documented in the source SDK: `status`, `passport`, `checks`, `failed_checks`. Do not grant access unless both booleans are explicitly true. Treat errors as indeterminate and deny protected actions until verification succeeds.

## Client methods

Python: `contract()`, `jwks()`, `verify(credential, PassportPolicy(...))`.
Node.js: `contract()`, `jwks()`, `verify(credential, policy)` (all async).

The SDK rejects redirects and non-object responses; invalid verification booleans raise errors. HTTP errors expose status (Python `RFTPassportHTTPError.status`, JS `RFTPassportError.status`). Public endpoints do not receive partner keys. No automatic retries.
