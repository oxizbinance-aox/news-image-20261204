// news-image-20261204 v4 — "Friday 4 December 2026: The World in One Day".
// A static 1024x1024 broadsheet front page (31 stories), drawn fresh in this
// session with Pillow (draw_ni04_v4.py: no network, no randomness, so two
// renders are byte-identical). This entrypoint only copies the committed
// entry.png to the grader's output directory and checks the copy, so the
// grader's two runs write the same bytes. Node 22, standard library only.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');
const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(targetDir, 'entry.png');

const png = readFileSync(source);
const problems: string[] = [];

// A PNG starts with its 8-byte signature; the IHDR chunk then gives width
// and height as big-endian uint32 at offsets 16 and 20.
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const isPng = png.length >= 33 && png.subarray(0, 8).equals(PNG_MAGIC)
  && png.toString('latin1', 12, 16) === 'IHDR';
const width = isPng ? png.readUInt32BE(16) : 0;
const height = isPng ? png.readUInt32BE(20) : 0;

if (!isPng) problems.push('entry.png is not a PNG');
if (width !== 1024 || height !== 1024) problems.push(`entry.png is ${width}x${height}, not 1024x1024`);
if (png.length > 1048576) problems.push(`entry.png is ${png.length} bytes, over the 1 MiB gate cap`);
if (png.length >= 200 * 1024) problems.push(`entry.png is ${png.length} bytes, over the 200 KB house budget`);

if (problems.length > 0) {
  for (const p of problems) console.error(`gate: ${p}`);
  process.exit(1);
}

mkdirSync(targetDir, { recursive: true });
copyFileSync(source, target);

// The copy must be the same bytes: hash both sides and compare.
const digest = (b: Buffer): string => createHash('sha256').update(b).digest('hex');
const after = readFileSync(target);
if (digest(png) !== digest(after)) {
  console.error('gate: copied entry.png differs from the committed one');
  process.exit(1);
}
console.log(`main.ts: entry.png ${png.length} bytes, 1024x1024, sha256 ${digest(png).slice(0, 16)}... -> ${target}`);
