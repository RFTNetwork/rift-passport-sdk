# Examples

These examples illustrate the API shape; they are not evidence of live service availability. Follow NOTICE.md before integration. Keep all verification calls server-side.

## Python — public contract

```python
from rft_passport import RFTPassportClient
print(RFTPassportClient().contract())
```

## Python — online decision

```python
import os
from rft_passport import RFTPassportClient, PassportPolicy, RFTPassportError

client = RFTPassportClient(partner_api_key=os.environ["RFT_PARTNER_API_KEY"])

def eligible(credential: str) -> bool:
    try:
        result = client.verify(credential, PassportPolicy(min_score=70, min_tier="TRUSTED", require_verified=True))
        return result["valid"] is True and result["eligible"] is True
    except (RFTPassportError, ValueError):
        return False
```

## Node.js — online decision

```javascript
import { RFTPassportClient } from './rft-passport.mjs';
const client = new RFTPassportClient({partnerApiKey: process.env.RFT_PARTNER_API_KEY});
export async function eligible(credential) {
  try {
    const result = await client.verify(credential, {min_score: 70, min_tier: 'TRUSTED', require_verified: true});
    return result.valid === true && result.eligible === true;
  } catch { return false; }
}
```

## Local checks

```sh
python -m unittest -v test_sdk.py
node --test test-sdk.mjs
```

These tests use synthetic data and mocked transport. They do not contact production.
