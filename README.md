# FIRST NOTE: Badge Presentation Sprint

[![make.fun · u-akun-cuan-first-note-badge-presentation-sprint-43a29b52](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/chnasa/first-note-badge-presentation-20261204/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/chnasa/first-note-badge-presentation-20261204/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

Program-drawn presentation of the FIRST NOTE stamp as a "Detail Passport"
card (dark navy `#0B1E3A` + gold `#D4A017`). This is **not a screenshot of
an earned badge** — every pixel is drawn in code by `main.py`, and nothing
in the image claims a real badge was earned. The handle shown is the
entrant's own: `@choirunisa-ilma`.

## What is shown

- Gold circular **FIRST NOTE** seal (dominant, ~55–60% of width) with a
  music note and "SYMPHONY PRELUDE".
- Name: **@CHOIRUNISA-ILMA** (72 px).
- **Prelude Pass No. 1284** (54 px).
- Melody, 8 notes with pitch + duration each (48 px):
  `C4=1 · E4=0.5 · G4=0.5 · A4=1 · G4=0.5 · E4=0.5 · D4=1 · C4=1`
  — durations sum to **Total: 6 beats** (verified by an `assert` in code).
- Piano keyboard strip at the bottom; the 8 melody notes are highlighted
  gold in playing order (numbers 1–8 on the keys).

## Run

```sh
python3 main.py        # variant C (default) -> /output/entry.png
python3 main.py A      # stamp top + details below
python3 main.py B      # stamp left + details right
python3 main.py C      # stamp centre + piano keyboard below
```

**Variant C is the submitted variant** (tournament champion — it won the
pairwise tournament over A and B and was the variant judged by the panel).
The grader runs the program with no arguments, so the default is C.

`VARIANT=A|B|C` env var works too; `OUTPUT_PATH` overrides the output
file (default `/output/entry.png`).

## Determinism

Fully deterministic: no wall clock, no randomness, no network, no external
input files. Python 3 + Pillow only. Fonts are DejaVu Sans/Serif from
`/usr/share/fonts/truetype/dejavu/` when present; if no TTF font exists at
all, text falls back to the Pillow default bitmap font upscaled (plus a
vector-drawn music note), so the program still renders instead of
crashing. Each variant rendered twice produces a byte-identical PNG
(same SHA256).

## Verified outputs (build 4 Dec 2026, fixer R2 ~13:45 WIB; default switched to C ~13:47 WIB)

| Variant | File | Size | SHA256 |
|---|---|---|---|
| A | `variants/variant-A.png` | 69.142 byte | `a01b764e5a02f51151283e0a74fdf8636afa4d0b5957dab0010f441f31631fff` |
| B | `variants/variant-B.png` | 79.841 byte | `9ea944d54dedb5eb3d4b5a4d2a6ed4b573bc24b4c228c299cc6bfc0bcc49eeee` |
| C | `variants/variant-C.png` | 68.575 byte | `3d00594392f563af7ea7b35d85462ee59cd697f0350756f1c4e15530c8ae8086` |

All three: PNG, 1024×1024, well under the 1 MiB gate (1.048.576 byte).
Default run (`python3 main.py`) writes variant C to `/output/entry.png`
with the same SHA256 as variant C.
