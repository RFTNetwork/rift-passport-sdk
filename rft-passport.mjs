/** RFT Passport Partner Verification v1 — public Node.js client. */
export class RFTPassportError extends Error {
  constructor(message, status = 0, body = null) {
    super(message);
    this.name = "RFTPassportError";
    this.status = status;
    this.body = body;
  }
}

export class RFTPassportClient {
  constructor({ baseUrl = "https://riftapp.click/api", partnerApiKey = "", timeoutMs = 8000 } = {}) {
    if (typeof process === "undefined" || !process.versions?.node || typeof window !== "undefined") throw new Error("Use this SDK only on a trusted Node.js backend");
    this.baseUrl = String(baseUrl).trim().replace(/\/+$/, "");
    if (this.baseUrl !== "https://riftapp.click/api") throw new Error("baseUrl must be the official HTTPS RIFT API");
    this.partnerApiKey = String(partnerApiKey || "").trim();
    if (this.partnerApiKey && this.partnerApiKey.length < 24) throw new Error("partnerApiKey must be at least 24 characters");
    this.timeoutMs = Number(timeoutMs);
    if (!(this.timeoutMs > 0 && this.timeoutMs <= 120000)) throw new Error("Invalid timeoutMs");
  }
  async contract() { return this.#request("GET", "/partner/v1/passport/contract"); }
  async jwks() { return this.#request("GET", "/passport/credential/jwks.json"); }

  async verify(credential, policy = {}) {
    if (typeof credential !== "string" || !credential.trim()) {
      throw new Error("credential is required");
    }

    if (!this.partnerApiKey) throw new Error("partnerApiKey is required for verification");
    if (!policy || typeof policy !== "object" || Array.isArray(policy)) throw new Error("policy must be an object");
    return this.#request("POST", "/partner/v1/passport/verify", {
      credential: credential.trim(),
      policy: {
        min_score: 0,
        min_tier: "UNVERIFIED",
        require_verified: false,
        require_wallet_connected: false,
        min_rft_tenure_days: 0,
        min_active_days: 0,
        min_missions_completed: 0,
        min_qualified_referrals: 0,
        ...policy,
      },
    }, true);
  }

  async #request(method, path, body = null, authenticated = false) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), this.timeoutMs);
    try {
      const response = await fetch(this.baseUrl + path, {
        method, redirect: "error", signal: controller.signal,
        headers: { Accept: "application/json", ...(authenticated ? { "X-RFT-Partner-Key": this.partnerApiKey } : {}), ...(body ? { "Content-Type": "application/json" } : {}) },
        body: body ? JSON.stringify(body) : undefined,
      });
      if (!response.ok) throw new RFTPassportError(`RFT Passport API returned HTTP ${response.status}`, response.status);
      const result = await response.json();
      if (!result || typeof result !== "object" || Array.isArray(result)) throw new RFTPassportError("Expected a JSON object");
      if (authenticated && (typeof result.valid !== "boolean" || typeof result.eligible !== "boolean" || (result.eligible && !result.valid))) throw new RFTPassportError("Invalid verification response");
      return result;
    } catch (error) {
      if (error instanceof RFTPassportError) throw error;
      throw new RFTPassportError("RFT Passport request failed or returned invalid JSON");
    } finally { clearTimeout(timeout); }
  }
}
