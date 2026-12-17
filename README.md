# Cat on the Keyboard — Denial

[![Competition](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![Rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/verrydimah-cpu/cat-on-keyboard-denial/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![Reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/verrydimah-cpu/cat-on-keyboard-denial/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

One-frame picture entry for the make.fun bounty **"Deny Everything: The Cat on
the Keyboard"**: an orange tabby caught sitting on the keyboard, one paw
raised in a "stop, wasn't me" gesture while the other is still planted on the
keys, keycaps flying. The glowing screen shows the gibberish it typed —
`ASDFGHJKL;;;;;;` — which somehow resolves into `ITWASNTMEOW!!!`, already
stamped **SENT!** The cat, side-eyeing the viewer with pleading brows and a
guilt sweat-drop, insists: *"ME? NEVER."*

## How it works

`main.py` is a deterministic, standard-library-only Python program. It draws
the scene with its own scanline rasterizer (ellipses, polygons, thick lines,
rounded rectangles, and a built-in 5×7 bitmap font) at 2× supersampling,
downsamples for anti-aliasing, and writes a 1024×1024 PNG to
`/output/entry.png` using its own PNG encoder (`zlib` + `struct`). No
third-party packages, no network, no randomness — every run produces the
identical image.

## Run

```sh
python3 -P -s main.py
# wrote /output/entry.png 1024x1024 ... bytes
```

## License

MIT — see [LICENSE](LICENSE).
