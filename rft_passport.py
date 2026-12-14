"""RFT Passport Partner Verification v1 — public server-side client."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from urllib.parse import urlsplit
from dataclasses import dataclass
from typing import Any

CONTRACT_VERSION = "rft-passport-verification-v1"

@dataclass(frozen=True)
class PassportPolicy:
    min_score: int = 0
    min_tier: str = "UNVERIFIED"
    require_verified: bool = False
    require_wallet_connected: bool = False
    min_rft_tenure_days: int = 0
    min_active_days: int = 0
    min_missions_completed: int = 0
    min_qualified_referrals: int = 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "min_score": self.min_score,
            "min_tier": self.min_tier,
            "require_verified": self.require_verified,
            "require_wallet_connected": self.require_wallet_connected,
            "min_rft_tenure_days": self.min_rft_tenure_days,
            "min_active_days": self.min_active_days,
            "min_missions_completed": self.min_missions_completed,
            "min_qualified_referrals": self.min_qualified_referrals,
        }


class RFTPassportError(RuntimeError):
    """Base SDK error."""


class RFTPassportHTTPError(RFTPassportError):
    def __init__(self, status: int, body: Any):
        self.status = int(status)
        self.body = body
        super().__init__(f"RFT Passport API returned HTTP {self.status}")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class RFTPassportClient:
    def __init__(self, base_url: str = "https://riftapp.click/api", partner_api_key: str = "", *, timeout_seconds: float = 8.0):
        self.base_url = str(base_url).strip().rstrip("/")
        parsed = urlsplit(self.base_url)
        if parsed.scheme != "https" or parsed.hostname != "riftapp.click" or parsed.port not in (None, 443) or parsed.username or parsed.password or parsed.path != "/api" or parsed.query or parsed.fragment:
            raise ValueError("base_url must be the official HTTPS RIFT API")
        self.partner_api_key = str(partner_api_key).strip()
        if self.partner_api_key and len(self.partner_api_key) < 24:
            raise ValueError("partner_api_key must be at least 24 characters")
        self.timeout_seconds = float(timeout_seconds)
        if not 0 < self.timeout_seconds <= 120:
            raise ValueError("invalid timeout_seconds")
        self._opener = urllib.request.build_opener(_NoRedirect())

    def contract(self) -> dict[str, Any]:
        return self._request("GET", "/partner/v1/passport/contract")

    def jwks(self) -> dict[str, Any]:
        return self._request("GET", "/passport/credential/jwks.json")

    def verify(self, credential: str, policy: PassportPolicy | None = None) -> dict[str, Any]:
        if not isinstance(credential, str) or not credential.strip():
            raise ValueError("credential is required")
        if not self.partner_api_key:
            raise ValueError("partner_api_key is required for verification")
        return self._request("POST", "/partner/v1/passport/verify", {"credential": credential.strip(), "policy": (policy or PassportPolicy()).as_dict()}, authenticated=True)

    def _request(self, method, path, body=None, *, authenticated=False):
        headers = {"Accept": "application/json"}
        if authenticated:
            headers["X-RFT-Partner-Key"] = self.partner_api_key
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body, separators=(",", ":")).encode("utf-8")
        req = urllib.request.Request(self.base_url + path, data=data, method=method, headers=headers)
        try:
            with self._opener.open(req, timeout=self.timeout_seconds) as response:
                result = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            # Never include server bodies or credentials in exception messages.
            raise RFTPassportHTTPError(exc.code, None) from None
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            raise RFTPassportError("RFT Passport request failed or returned invalid JSON") from None
        if not isinstance(result, dict):
            raise RFTPassportError("Expected a JSON object")
        if authenticated and (type(result.get("valid")) is not bool or type(result.get("eligible")) is not bool or (result["eligible"] and not result["valid"])):
            raise RFTPassportError("Invalid verification response")
        return result
