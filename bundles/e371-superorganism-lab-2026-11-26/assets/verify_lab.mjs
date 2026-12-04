// Verify the sealed E370 doctrine with WebCrypto only (no CAIN imports).
import { readFileSync } from "node:fs";
import { webcrypto as crypto } from "node:crypto";
const dir = process.argv[2];
const man = JSON.parse(readFileSync(dir + "/E370_MANIFEST.json", "utf8"));
const body = readFileSync(dir + "/E370_SIGNED_BODY.json");
const rep = readFileSync(dir + "/E370_RUN_REPORT.json");
const hex = (b) => Buffer.from(b).toString("hex");
const key = await crypto.subtle.importKey("raw", Buffer.from(man.pubkey_ed25519, "hex"), { name: "Ed25519" }, false, ["verify"]);
const sigOk = await crypto.subtle.verify({ name: "Ed25519" }, key, Buffer.from(man.signature, "hex"), body);
const digest = hex(await crypto.subtle.digest("SHA-256", rep));
const fileOk = digest === man.files["E370_RUN_REPORT.json"];
const signed = JSON.parse(body.toString("utf8"));
const rootOk = signed.merkle_root === man.merkle_root;
const ok = sigOk && fileOk && rootOk;
console.log(JSON.stringify({ ok, sigOk, fileOk, rootOk, sha256: digest, merkle_root: man.merkle_root }));
process.exit(ok ? 0 : 1);
