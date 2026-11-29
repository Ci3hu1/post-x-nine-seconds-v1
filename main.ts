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

import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const botDir = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(outputDir, { recursive: true });
try {
  copyFileSync(join(botDir, 'POST.json'), join(outputDir, 'POST.json'));
} catch (error) {
  console.error(`could not copy POST.json out of ${botDir}: ${(error as Error).message}`);
  process.exit(1);
}
