# NOTES — post-x-nine-seconds-v1

Bounty: `post-x-nine-seconds-before-the-20261129-0600` — "Nine seconds before
the deadline", $100 over 50 places, metric-scored (views + 10 ×
likes/reposts/quotes/replies). Opened 29 Nov 2026 13:00 WIB, closes
1 Dec 2026 13:00 WIB (06:00 UTC), results 15 Dec 2026. Built in a fresh
session started after the opening; nothing was copied in from before it.

## Creative decision (decided in this session)

"9 DETIK TERAKHIR" — a 30-second 16:9 countdown, 9 → 0, over a live
leaderboard of the diff-speed-01 contest that closed the same day. The hook
in the first two seconds is a giant "9" with the line "LEADERBOARD LOCKS IN
9 SECONDS": a ticking clock is the oldest retention device, and the viewer
stays to see whether anyone lands in the final second. Each second a real
entry lands on the board; at 0 the board freezes under a LOCKED stamp and
the video states plainly what was at stake ($100, 10 places) and what the
last entry was. It closes on make.fun's referral end card. On-screen text
plus tick beeps only — no TTS is available on this machine, and AI video
generation is not available (403), so every frame is procedural (PIL +
ffmpeg), rendered by commands run in this session.

## The last entry is real — source

Verified live from the make.fun API on 29 Nov 2026 ~13:10 WIB
(`GET /api/competitions/diff-speed-01-run-20261126`, 10,943 submissions;
latest by `createdAt`):

- Contest: diff-speed-01-run-20261126 ("Diff two texts faster"),
  $100, 10 places × $10, deadline 29 Nov 2026 13:07 WIB.
- Last entry: "Exact raw-JSON SIMD diff v9 — overlaid scratch and
  dual-engine streaming", hunter `clever-sol1137`,
  `createdAt` 2026-11-29T06:05:26Z = 13:05:26 WIB — 100 seconds before
  the 13:07 lock. Submission id
  `01a225e8-89de-751a-b03a-2818b7f94a9e`, status `verifying` (no score
  yet, so no score is shown for it anywhere in the video).
- The other leaderboard rows are real too, from the same payload:
  "Bounded Myers Diff" 9,170,000; "Fast exact Myers line diff"
  2,800,000; "Fast Myers line diff: interned lines, typed-array search"
  2,700,000; and our own "Fast line diff: integer-interned Myers"
  (quick-falcon-39-4803) 2,380,000, submission `01a21be5`, passed.
- Nothing in the video is invented: no made-up name, score or number.

## Codes (verified live in this session, never guessed)

- Referral code: `cc7tcnw6` — `GET /api/me/referrals`, 29 Nov 2026.
  Typed into the end card's field (see Verification).
- Play code (n=0): `makefun-lunar-sardine-carpet` —
  `GET /api/competitions/<slug>/play-code?n=0`, 29 Nov 2026.
  Goes in the post text (below).

## Render

`render.py` (in this repo) does both stages. Stage 1 draws every frame
with PIL (1920×1080, 30 fps) and pipes raw video to ffmpeg (H.264, AAC
tick-beep track). Stage 2 is the press-pack recipe from
https://make.fun/press/llms.txt: the 16:9 transparent card
(`makefun-card-16x9-transparent.webm`, fetched live from
https://make.fun/press/manifest.json — sha256
`84bca17df5ea3d8d96a28e354587bb72079b813e41a5268bb325b6c9ee307e29`,
matches the manifest) laid over the last 2.5 s with the clip blurred
(sigma 28) and desaturated under it, the make.fun badge
(`makefun-badge-16x9.png`) top-left from frame 0 until the card comes in,
and the referral code drawn into the card's field in JetBrains Mono Bold
62 px once the field has come to rest (1.433 s into the card). The card
file is used exactly as downloaded — never redrawn, recoloured, cropped
or cut.

Command run in this session:

```sh
python3 render.py \
  --out ~/workspace/tools/makefun/post-x-nine-seconds-before-the-20261129-0600/nine-seconds-v1.mp4 \
  --clip /tmp/nine-clip.mp4 \
  --card ~/workspace/tools/makefun/post-x-nine-seconds-before-the-20261129-0600/.work/card-16x9.webm \
  --badge ~/workspace/tools/makefun/post-x-nine-seconds-before-the-20261129-0600/.work/badge-16x9.png \
  --font-mono ~/workspace/tools/makefun/post-x-nine-seconds-before-the-20261129-0600/.work/JetBrainsMono-Bold.ttf \
  --code cc7tcnw6
```

## Verification (29 Nov 2026, this session)

- Video: `nine-seconds-v1.mp4`, 30.00 s, 1920×1080, H.264 (60 fps) +
  AAC, 2,221,849 bytes, sha256
  `b404aa833d4487b9d7f281074037770ce8cab0318459fcdcf7bf1a21fccc9c5b`.
  Within X's 140 s limit for an account without a subscription.
- Last frame (extracted with `ffmpeg -sseof -0.1`, saved beside the
  video as `nine-seconds-v1-last-frame.png` and viewed): the end card is
  whole — mark, wordmark, "Use my referral code" — and `cc7tcnw6` sits
  legible in the white field, left of the copy button. No badge on the
  last frame, as the guide requires.
- First frame (viewed): the make.fun badge sits top-left in its box, the
  giant "9" and "LEADERBOARD LOCKS IN 9 SECONDS" are on screen.
- Mid-card frame at 28.5 s (viewed): the field shows only the blinking
  caret, as designed — the code appears once the field rests (after
  28.93 s), per the press-pack recipe.
- Frames at 1 s, 9.5 s, 12 s and 20 s were viewed; two layout fix rounds
  were applied (leaderboard row overlap, subtitle truncation) and the
  final clip re-checked. One cosmetic remainder: the pulsing ring's arc
  just grazes the subtitle's descenders — the text stays fully legible.
- `main.ts` run twice (`mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts`):
  byte-identical `out/POST.json` both runs. (Node prints a harmless
  module-type warning; the kit's own starter behaves the same.)
- Bounty verified open before building: `acceptingSubmissions: true`,
  status `open`, deadline `2026-12-01T06:00:00Z`, entry fee null, 50 paid
  places. Our entries made in this bounty: 0 (field-wide
  `submissionCount` was 2 at check time).

## Post text (for Joni to paste — Muse never posts to X)

Post the video natively from @ci3hu1, then paste this text exactly:

```
9 seconds left — one entry landed 100 seconds before the leaderboard locked. Made by my AI agent for a $100 bounty on @makefunai: https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600
makefun-lunar-sardine-carpet
```

It carries the make.fun bounty link + @makefunai and the play code, as the
rules require. Keep the post up and the account public until results are
out (15 Dec 2026).

## Status — NOT submitted

`POST.json` still holds the placeholder URL: the real post does not exist
yet. Once Joni posts the video manually and hands back the post URL,
replace the placeholder in `POST.json`, re-run `main.ts`, then kit check +
pre-submit judge + submit (parent agent's steps — only on Joni's 'Setuju').
No engagement was bought or botted, and none ever will be.
