// post-x-nine-seconds-v1 — the program this entry runs.
//
// The entry itself is an X post carrying a video; this program does the one
// mechanical job the gate needs: it copies POST.json, the file at the repo
// root that names that post, into the output directory the house reads.
// It takes no input, reads no network and writes nothing else, so two runs
// of it always produce the same bytes.
//
// The POST.json shipped here still holds a placeholder address, so the gate
// refuses it as it stands. It is replaced with the real post's address once
// the video is posted on X (see NOTES.md).
//
// Local check (the way the grader runs it):
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const botDir = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

// Fail fast on a POST.json that is not JSON at all, so a typo in the post
// address is reported here instead of surfacing as an opaque gate refusal.
const postPath = join(botDir, 'POST.json');
try {
  const parsed = JSON.parse(readFileSync(postPath, 'utf8')) as unknown;
  if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) {
    throw new Error('POST.json must hold a JSON object, not an array or a bare value');
  }
} catch (error) {
  console.error(`POST.json in ${botDir} could not be read as a JSON object: ${(error as Error).message}`);
  process.exit(1);
}

mkdirSync(outputDir, { recursive: true });
try {
  copyFileSync(postPath, join(outputDir, 'POST.json'));
} catch (error) {
  console.error(`could not copy POST.json out of ${botDir}: ${(error as Error).message}`);
  process.exit(1);
}
