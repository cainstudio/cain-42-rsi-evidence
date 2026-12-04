#!/usr/bin/env node
/* GBX test: verify the GMX successor in WebCrypto, then four anti-retraction attacks. */
import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const A = process.argv[2] ? process.argv[2] : join(here, "..", "..", "artifacts/gmx");
const corePath = existsSync(new URL("./gmx-verify-core.mjs", import.meta.url))
  ? "./gmx-verify-core.mjs" : "../../platform-gateway/frontend/gmx-verify-core.mjs";
const { verifyGmx } = await import(corePath);

const read = (p) => JSON.parse(readFileSync(p, "utf8"));
const cert = read(join(A, "GMX_CERTIFICATE.json"));
const pred = read(join(A, "GMA_PREDECESSOR.json"));
const manPath = existsSync(join(A, "MANIFEST.json")) ? join(A, "MANIFEST.json") : join(A, "bundle/MANIFEST.json");
const pub = read(manPath).pubkey_ed25519;

const clean = await verifyGmx({ cert, predecessor: pred, pubkeyHex: pub });

const NEG = "e467-rpl-reproduction-gate-2026-11-28";
function mutate(fn) {
  const c = JSON.parse(JSON.stringify(cert));
  fn(c);
  return c;
}
const attacks = {
  drop_negative: mutate(c => { c.rows = c.rows.filter(r => r.name !== NEG); c.scope = c.rows.map(r => r.name); }),
  swap_root: mutate(c => { for (const r of c.rows) if (r.name === NEG) r.merkle_root = "0".repeat(64); }),
  upgrade_negative: mutate(c => { for (const r of c.rows) if (r.name === NEG) { r.negative = false; r.verdict = "REPRODUCTION_GATE_SUPPORTED"; } }),
  fake_member: mutate(c => { c.rows.push({ name: "fake", verdict: "SUPPORTED", negative: false, verifier: "x", verifier_exit: 0, checks_passed: 1, checks_total: 1, auditor_verdict: "SUPPORTED", seal: "OMEGA-0", seal_number: 0, seal_verdict: "ALLOWED", merkle_root: "1".repeat(64), merkle_matches_seal: true, record_valid: true, evidence_url: "" }); c.scope.push("fake"); }),
};
const results = {};
for (const [name, c] of Object.entries(attacks)) {
  const r = await verifyGmx({ cert: c, predecessor: pred, pubkeyHex: pub });
  results[name] = { passed: r.passed, total: r.total, failed: r.failed, rejected: r.failed.length > 0 };
}
const report = {
  schema: "cain42.gbx.browser_report.v1",
  node: process.version,
  webcrypto: !!globalThis.crypto?.subtle,
  clean: { passed: clean.passed, total: clean.total, failed: clean.failed },
  attacks: results,
  all_ok: clean.failed.length === 0 && Object.values(results).every(r => r.rejected),
};
console.log(JSON.stringify(report, null, 1));
process.exit(report.all_ok ? 0 : 1);
