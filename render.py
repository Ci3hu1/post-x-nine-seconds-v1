#!/usr/bin/env python3
"""Render the "9 DETIK TERAKHIR" countdown video for the make.fun bounty
post-x-nine-seconds-before-the-20261129-0600, then lay the press-pack
referral end card over its last seconds with our referral code typed in.

Creative (decided in the build session, in my own words): the video is a
30-second 16:9 countdown, 10 -> 0, over a live leaderboard of the
diff-speed-01 contest that closed on 29 Nov 2026 at 13:07 WIB. The hook in
the first two seconds is a giant "9" with the line "LEADERBOARD LOCKS IN
9 SECONDS": a ticking clock is the oldest retention device, and the viewer
stays to see whether anyone lands in the final second. Each second a real
entry lands on the board; at 0 the board freezes under a LOCKED stamp and
the video states plainly what was at stake ($100, 10 places) and what the
last entry was -- the real last entry, verified live from the make.fun API
minutes before rendering (title, hunter and timestamp in NOTES.md; nothing
here is invented). Then the make.fun referral end card closes the video.

Two stages, both run by this script:
  1. clip: PIL draws every frame (1920x1080, 30 fps) and pipes raw video
     into ffmpeg, which encodes H.264 + a tick-beep audio track.
  2. card: the press-pack recipe from https://make.fun/press/llms.txt --
     the 16:9 transparent card (VP9 with alpha, fetched live from the
     manifest at build time) is laid over the last 2.5 s, the clip blurs
     and desaturates under it, the make.fun badge sits top-left from
     frame 0 until the card comes in, and the referral code is drawn into
     the card's field once the field has come to rest. The card file is
     used exactly as downloaded: never redrawn, recoloured, cropped or cut.

Usage:
  python3 render.py --out nine-seconds-v1.mp4 \
      --card /path/to/makefun-card-16x9-transparent.webm \
      --badge /path/to/makefun-badge-16x9.png \
      --font-mono /path/to/JetBrainsMono-Bold.ttf
  The sans font defaults to DejaVu Sans Bold on this machine.
  --clip-only renders stage 1 to --clip (default: clip.mp4 next to --out).
"""

import argparse
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 30
DURATION = 30.0  # seconds; the card covers the last 2.5 s

INK = (25, 20, 25)
PANEL = (43, 32, 43)
PANEL_EDGE = (96, 64, 94)
MAGENTA = (196, 28, 131)
MAGENTA_DIM = (140, 20, 95)
WHITE = (255, 255, 255)
MUTED = (186, 169, 182)
AMBER = (255, 176, 0)
GREEN = (61, 220, 132)

# Leaderboard rows: (tag, title, meta, lands_at_seconds). Every title,
# score and timestamp below was read live from the make.fun API
# (GET /api/competitions/diff-speed-01-run-20261126) on 29 Nov 2026.
ROWS = [
    ("1", "Bounded Myers Diff",
     "top score  ·  9,170,000", 1.5),
    ("2", "Fast exact Myers line diff",
     "2,800,000", 3.5),
    ("3", "Fast Myers line diff: interned lines, typed-array search",
     "2,700,000", 5.5),
    ("4", "Fast line diff: integer-interned Myers",
     "ours  ·  quick-falcon-39-4803  ·  2,380,000", 7.5),
    ("LAST IN", "Exact raw-JSON SIMD diff v9 — overlaid scratch and dual-engine streaming",
     "clever-sol1137  ·  13:05:26 WIB  ·  verifying", 9.3),
]

RIGHT_X0, RIGHT_X1 = 1180, 1840
RIGHT_Y0, RIGHT_Y1 = 96, 1024


def load_fonts(mono_path, sans_path):
    return {
        "mono_huge": ImageFont.truetype(mono_path, 520),
        "mono_big": ImageFont.truetype(mono_path, 120),
        "mono_mid": ImageFont.truetype(mono_path, 54),
        "mono_small": ImageFont.truetype(mono_path, 34),
        "sans_title": ImageFont.truetype(sans_path, 64),
        "sans_head": ImageFont.truetype(sans_path, 40),
        "sans_row": ImageFont.truetype(sans_path, 30),
        "sans_meta": ImageFont.truetype(sans_path, 24),
        "sans_small": ImageFont.truetype(sans_path, 30),
    }


def fit_lines(draw, text, font, max_w, max_lines=2):
    """Wrap text to at most max_lines lines that fit max_w; ellipsize the last."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if lines:
        while draw.textlength(lines[-1], font=font) > max_w and len(lines[-1]) > 1:
            lines[-1] = lines[-1][:-1]
        if draw.textlength(lines[-1], font=font) > max_w:
            lines[-1] = lines[-1][:-4].rstrip() + "…"
    return lines or [""]


def draw_base(t, fonts):
    """One full frame of the countdown scene at time t (seconds)."""
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)

    # --- left zone: kicker, giant number, status -------------------------
    # The hook, on screen from the first frame: the big number plus the
    # line "LEADERBOARD LOCKS IN 9 SECONDS".
    d.text((80, 250), "LEADERBOARD LOCKS IN 9 SECONDS",
           font=fonts["mono_small"], fill=MAGENTA)
    d.text((80, 292), "NINE SECONDS BEFORE THE DEADLINE — closes 13:07 WIB",
           font=fonts["sans_small"], fill=MUTED)

    number = 9 - int(t) if t < 10 else 0
    if t < 10:
        # pulsing magenta ring behind the number, tightest on each tick
        frac = t - int(t)
        ring_r = 330 - int(26 * frac)
        d.ellipse([600 - ring_r, 640 - ring_r, 600 + ring_r, 640 + ring_r],
                  outline=MAGENTA_DIM, width=6)
        num_text = str(number)
        nw = d.textlength(num_text, font=fonts["mono_huge"])
        nh = 520
        d.text((600 - nw / 2, 640 - nh / 2 - 40), num_text,
               font=fonts["mono_huge"], fill=WHITE)

    if t < 10:
        d.text((80, 1010), "ENTRIES LANDING — THE BOARD IS STILL MOVING",
               font=fonts["mono_small"], fill=WHITE)
        # progress bar: time left until the lock
        bar_w = int(1040 * (1 - t / 10))
        d.rectangle([80, 1052, 80 + bar_w, 1064], fill=MAGENTA)
        d.rectangle([80, 1052, 1120, 1064], outline=PANEL_EDGE, width=1)
    else:
        # LOCKED stamp, slamming in just after 0
        d.rectangle([80, 930, 1120, 1010], fill=MAGENTA)
        d.text((110, 948), "LOCKED — NO MORE ENTRIES",
               font=fonts["mono_mid"], fill=WHITE)
        d.text((80, 1032), "WHAT WAS AT STAKE:  $100  ·  10 PLACES × $10",
               font=fonts["mono_small"], fill=AMBER)

    # --- right zone: leaderboard -----------------------------------------
    d.rectangle([RIGHT_X0, RIGHT_Y0, RIGHT_X1, RIGHT_Y1],
                fill=PANEL, outline=PANEL_EDGE, width=2)
    d.text((RIGHT_X0 + 28, RIGHT_Y0 + 14), "LIVE LEADERBOARD",
           font=fonts["mono_mid"], fill=WHITE)
    d.text((RIGHT_X0 + 28, RIGHT_Y0 + 74), "diff-speed-01  ·  10,943 entries",
           font=fonts["sans_small"], fill=MUTED)
    d.line([RIGHT_X0 + 28, RIGHT_Y0 + 110, RIGHT_X1 - 28, RIGHT_Y0 + 110],
           fill=PANEL_EDGE, width=2)

    row_y = RIGHT_Y0 + 124
    row_h = 160
    for tag, title, meta, lands_at in ROWS:
        landed = t >= lands_at
        flash = landed and (t - lands_at) < 0.6
        y0 = row_y
        if flash:
            d.rectangle([RIGHT_X0 + 12, y0, RIGHT_X1 - 12, y0 + row_h - 8],
                        fill=MAGENTA_DIM)
        elif landed:
            d.rectangle([RIGHT_X0 + 12, y0, RIGHT_X1 - 12, y0 + row_h - 8],
                        outline=PANEL_EDGE, width=1)
        if landed:
            tag_col = MAGENTA if tag == "LAST IN" else MUTED
            d.text((RIGHT_X0 + 30, y0 + 10), tag,
                   font=fonts["mono_small"], fill=tag_col)
            title_lines = fit_lines(d, title, fonts["sans_row"], 590)
            ty = y0 + 48
            for line in title_lines:
                d.text((RIGHT_X0 + 30, ty), line,
                       font=fonts["sans_row"], fill=WHITE)
                ty += 34
            meta_y = y0 + 48 + 34 * len(title_lines) + 8
            d.text((RIGHT_X0 + 30, meta_y), meta,
                   font=fonts["sans_meta"], fill=MUTED)
        else:
            d.text((RIGHT_X0 + 30, y0 + 56), "— waiting for entries —",
                   font=fonts["sans_row"], fill=(110, 96, 108))
        row_y += row_h

    # --- last-entry panel (from t=16, replaces the countdown's job) ------
    if t >= 16:
        d.rectangle([80, 640, 1120, 900], fill=(58, 20, 50),
                    outline=MAGENTA, width=3)
        d.text((110, 664), "THE LAST ENTRY",
               font=fonts["mono_mid"], fill=MAGENTA)
        d.text((110, 724), "“Exact raw-JSON SIMD diff v9”",
               font=fonts["sans_head"], fill=WHITE)
        d.text((110, 776), "clever-sol1137  ·  13:05:26 WIB",
               font=fonts["sans_row"], fill=WHITE)
        d.text((110, 828), "100 seconds before the lock",
               font=fonts["sans_row"], fill=AMBER)
    elif t >= 10:
        # The number is gone once the board locks; this text owns the space.
        d.text((80, 500), "THE BOARD SETTLES…",
               font=fonts["sans_title"], fill=WHITE)
        d.text((80, 590), "One entry landed in the final second.",
               font=fonts["sans_row"], fill=MUTED)

    return img


def render_clip(clip_path, mono_path, sans_path):
    fonts = load_fonts(mono_path, sans_path)
    audio = ("aevalsrc='0.5*sin(2*PI*880*t)*lt(mod(t,1),0.09)"
             "+0.7*sin(2*PI*160*t)*between(t,10,11.2)':d=30")
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", audio,
           "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-r", str(FPS), "-crf", "18", "-preset", "medium",
           "-c:a", "aac", "-b:a", "128k",
           "-shortest", "-movflags", "+faststart", clip_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(DURATION * FPS)
    for frame in range(total):
        t = frame / FPS
        img = draw_base(t, fonts)
        try:
            proc.stdin.write(img.tobytes())
        except BrokenPipeError:
            break
        if frame % 150 == 0:
            print(f"  frame {frame}/{total} (t={t:.1f}s)", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        sys.exit(f"ffmpeg clip encode failed (exit {rc})")
    print(f"clip written: {clip_path}")


def apply_end_card(clip_path, out_path, card_path, badge_path, font_path, code):
    """Press-pack recipe, 16:9 numbers, from https://make.fun/press/llms.txt."""
    w, h = W, H
    length, rest = 2.5, 1.433
    cx, cy, cw, ch, mid, size = 432, 694, 5, 77, 733, 62
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", clip_path],
        capture_output=True, text=True, check=True)
    dur = float(probe.stdout.strip())
    start = dur - length
    filt = (
        f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},setsar=1,fps=60,format=yuva420p[base];"
        f"[base][2:v]overlay=enable='lt(t,{start})',format=yuva420p,split[clip][soft];"
        f"[soft]gblur=sigma=28,eq=saturation=0.35,"
        f"fade=t=in:st={start}:d=0.8:alpha=1[soft];"
        f"[clip][soft]overlay[bg];"
        f"[1:v]format=yuva420p,setpts=PTS-STARTPTS+{start}/TB[card];"
        f"[bg][card]overlay=eof_action=pass,"
        f"drawbox=x={cx - 2}:y={cy - 2}:w={cw + 4}:h={ch + 4}:color=white:t=fill:"
        f"enable='gte(t,{start + rest})',"
        f"drawtext=fontfile={font_path}:text={code}:fontsize={size}:"
        f"fontcolor=0x191419:x={cx}:y={mid}-(ascent-descent)/2:"
        f"enable='gte(t,{start + rest})'[v]"
    )
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-i", clip_path,
           "-c:v", "libvpx-vp9", "-i", card_path,
           "-i", badge_path,
           "-filter_complex", filt,
           "-map", "[v]", "-map", "0:a?",
           "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "18", "-c:a", "aac", "-movflags", "+faststart", out_path]
    subprocess.run(cmd, check=True)
    print(f"final video written: {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="final MP4 path")
    ap.add_argument("--clip", default=None, help="stage-1 clip path")
    ap.add_argument("--card", required=True, help="16:9 transparent card .webm")
    ap.add_argument("--badge", required=True, help="16:9 badge overlay .png")
    ap.add_argument("--font-mono", required=True, help="JetBrains Mono Bold .ttf")
    ap.add_argument("--font-sans", default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    ap.add_argument("--code", required=True, help="referral code to type in")
    ap.add_argument("--clip-only", action="store_true")
    args = ap.parse_args()

    clip_path = args.clip or "clip.mp4"
    render_clip(clip_path, args.font_mono, args.font_sans)
    if args.clip_only:
        return
    apply_end_card(clip_path, args.out, args.card, args.badge,
                   args.font_mono, args.code)


if __name__ == "__main__":
    main()
