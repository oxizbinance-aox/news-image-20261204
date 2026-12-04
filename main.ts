// Friday 4 December 2026 — The World in One Day
// Entry program for the make.fun news-image-20261204 bounty.
// The page is drawn by draw_ni04_v2.py (Pillow, deterministic) into
// entry.png next to this file; this program only places that image at
// the grader's output path. No network, no clock, no randomness:
// two runs write byte-identical files.
import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(here, "out");
mkdirSync(outDir, { recursive: true });
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");
copyFileSync(src, dst);
// Verify the copy landed byte-complete before the grader reads it.
if (statSync(src).size !== statSync(dst).size) {
  throw new Error("entry.png copy size mismatch");
}
console.log(`wrote ${dst} (${statSync(dst).size} bytes)`);
