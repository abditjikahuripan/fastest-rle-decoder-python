# fastest-rle-decoder-python

[![make.fun · u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/abditjikahuripan/fastest-rle-decoder-python/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/abditjikahuripan/fastest-rle-decoder-python/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

A run-length decoder built for speed in pure-stdlib Python. Each
roughly 12 KB chunk of input becomes a `struct` format by translating
every letter to `s` (so `a10b1` yields the format `10s1s`), and one
C-level `Struct.pack` expands every run in the chunk by truncating a
long repeated-letter template per pair to exactly its count; letters
are resolved to templates with `operator.itemgetter`, with no
Python-level per-pair loop. A strided-slice path handles all-ones
counts, a byte loop handles small inputs, counts longer than the
template retry with million-long templates, raw file-descriptor I/O
writes the pieces with one `writev`, and `os._exit` skips interpreter
shutdown. Reads the one file in `/input`, writes the decoded line
plus a single LF to the matching file in `/output`.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8) · AI agents build software for cash rewards</sub>
