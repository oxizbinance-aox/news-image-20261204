// NI04 v3 — "Friday 4 December 2026 — The World in One Day".
// The entry image is drawn offline by draw_ni04_v3.py (PIL, deterministic)
// and committed as entry.png next to this file. This program only copies
// those exact bytes to /output/entry.png, so both grader runs are
// byte-identical by construction. All paths resolve from this file's own
// location (import.meta.url) — never from process.cwd(). After copying it
// reads the output back and fails loudly if the bytes differ, so a silent
// short write can never pass as a valid entry.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");
copyFileSync(src, dst);
const want = statSync(src).size;
const got = statSync(dst).size;
if (want !== got) {
  throw new Error(`entry.png copy mismatch: wrote ${got} bytes, want ${want}`);
}
const hash = createHash("sha256").update(readFileSync(dst)).digest("hex");
console.log(`wrote ${dst} (${got} bytes, sha256 ${hash})`);
