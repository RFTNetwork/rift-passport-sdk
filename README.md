<div align="center">
<img src="https://github.com/RFTNetwork.png?size=200" width="100" alt="RIFT Network" />

# RIFT Passport SDK

**Digital identity · Credential verification · Reputation integration**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-22%2B-339933?style=for-the-badge)](https://nodejs.org/)
[![RIFT](https://img.shields.io/badge/RIFT-Official-D4AF37?style=for-the-badge)](https://riftapp.click)
</div>

## Overview

A limited public preview of the RFT Passport Partner Verification v1 client, derived from the RIFT application SDK. It provides server-side access to the published verification contract, public keys (JWKS) and online credential verification with eligibility policies. It does not issue credentials, calculate reputation or manage campaigns, allocations, claims or settlement.

## Quick start

Read [INTEGRATION.md](INTEGRATION.md) and [EXAMPLES.md](EXAMPLES.md). Python 3.10+ and Node.js 22+ are intended runtimes; no third-party runtime dependencies. The clients can read the public contract and JWKS without a partner key. Online verification needs a partner key issued by RIFT; contact [official support](https://t.me/RFTSupport_bot) for availability. No registration or production availability is guaranteed.

## Documentation

- [API reference](API.md)
- [Integration guide](INTEGRATION.md)
- [Examples](EXAMPLES.md)
- [Security](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Rights notice](NOTICE.md)

## Status

Preview; local mocked transport tests only. Live verification with a real partner key has not been validated for this release. No package is published to npm or PyPI. Offline signature verification is not included in this preview; retrieving JWKS alone is not verification.

[Website](https://riftapp.click) · [Documentation](https://github.com/RFTNetwork/rift-docs) · [Security](https://github.com/RFTNetwork/rift-security)

Copyright © 2026 RIFT Network. See NOTICE.md before reuse.
