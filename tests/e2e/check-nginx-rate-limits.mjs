import assert from "node:assert/strict";

const [baseUrl, mode] = process.argv.slice(2);
assert.ok(baseUrl && ["enforced", "dry-run"].includes(mode),
  "Usage: node tests/e2e/check-nginx-rate-limits.mjs BASE_URL enforced|dry-run");

// Valid request shape, deliberately nonexistent account; no real credentials.
const statuses = [];
for (let attempt = 0; attempt < 24; attempt++) {
  const response = await fetch(`${baseUrl}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: "nginx_rate_limit_probe", password: "not-a-real-login-password" }),
    signal: AbortSignal.timeout(15_000),
  });
  statuses.push(response.status);
  await response.arrayBuffer();
}
assert.ok(statuses.every(status => status === 401 || status === 429),
  `Unexpected probe responses: ${statuses.join(", ")}`);
assert.ok(statuses.includes(401), "The probe must reach the authentication endpoint");
const throttled = statuses.filter(status => status === 429).length;
if (mode === "enforced") assert.ok(throttled > 0, "Production Nginx limits did not enforce 429");
else assert.equal(throttled, 0, "Functional fixture is still throttling its shared client");
console.log(`PASS: Nginx ${mode}; ${statuses.length - throttled} unauthorized, ${throttled} throttled`);
