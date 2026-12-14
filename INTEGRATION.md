# Integration guide

1. Review the [rights notice](NOTICE.md) and obtain any required permission before integrating or redistributing the SDK.
2. Contact RIFT support to ask whether partner onboarding is available. Request a scoped partner key; never generate your own production key or expose it in a frontend.
3. Keep the key in backend secret storage, injected as `RFT_PARTNER_API_KEY`. A credential is also sensitive bearer data; obtain it only with user authorization and avoid logs or analytics.
4. Fetch the machine-readable contract and choose a policy appropriate to the permitted use. Follow applicable privacy requirements and minimize retention.
5. Verify the credential on a trusted backend; require `valid` and `eligible` to be true. Fail closed on network errors, rate limits, or malformed responses. Do not equate eligibility with legal identity, account ownership for your own service, or entitlement to funds.
6. Use online checks for current status. JWKS is public key material, not proof of current revocation status.

The preview restricts requests to the official HTTPS API, disallows redirects and has a request timeout. It is not a production security audit. Bind credentials to your own authorized session and do not accept arbitrary user-selected policies for protected decisions.
