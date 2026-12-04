#!/usr/bin/env node
/* GMC browser-check test: run the WebCrypto verifier on the real certificate, then on a tampered copy.
 * Prints a JSON report. No CAIN code, no Python. */
import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const corePath = existsSync(new URL("./gma-verify-core.mjs", import.meta.url))
  ? "./gma-verify-core.mjs" : "../../platform-gateway/frontend/gma-verify-core.mjs";
const { verifyGma } = await import(corePath);

const here = dirname(fileURLToPath(import.meta.url));
const A = process.argv[2] ? process.argv[2] : join(here, "..", "..", "artifacts/gma");
const read = (p) => JSON.parse(readFileSync(p, "utf8"));
const cert = read(join(A, "GMA_CERTIFICATE.json"));
const scope = read(join(A, "GMA_SCOPE.json"));
const snap = read(join(A, "GMA_SEAL_SNAPSHOT.json"));
const manPath = existsSync(join(A, "MANIFEST.json")) ? join(A, "MANIFEST.json") : join(A, "bundle/MANIFEST.json");
const man = read(manPath);
const pub = man.pubkey_ed25519;

const clean = await verifyGma({ cert, scope, snapshot: snap, pubkeyHex: pub });

const tampered = JSON.parse(JSON.stringify(cert));
tampered.rows[0].merkle_root = "0".repeat(64);
const bad = await verifyGma({ cert: tampered, scope, snapshot: snap, pubkeyHex: pub });

const wrongRoot = JSON.parse(JSON.stringify(cert));
wrongRoot.scope_root = "0".repeat(64);
const badRoot = await verifyGma({ cert: wrongRoot, scope, snapshot: snap, pubkeyHex: pub });

const report = {
  schema: "cain42.gmc.browser_report.v1",
  node: process.version,
  webcrypto: !!globalThis.crypto?.subtle,
  clean: { passed: clean.passed, total: clean.total, failed: clean.failed },
  tamper_row: { passed: bad.passed, total: bad.total, failed: bad.failed, rejected: bad.failed.length > 0 },
  tamper_scope_root: { passed: badRoot.passed, total: badRoot.total, failed: badRoot.failed, rejected: badRoot.failed.length > 0 },
  all_ok: clean.failed.length === 0 && bad.failed.length > 0 && badRoot.failed.length > 0,
};
console.log(JSON.stringify(report, null, 1));
process.exit(report.all_ok ? 0 : 1);
