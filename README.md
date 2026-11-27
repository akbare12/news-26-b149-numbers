# The World in One Page — 26 November 2026

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b149-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b149-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up Thursday 26 November 2026: **50 stories, 10 regions**.

- **Heroes:** Macy's 100th Thanksgiving Parade postponed (first weather delay
  ever) · IRGC claims 2 tankers hit by mines in the Strait of Hormuz ·
  Trump tariffs — global markets rebound.
- **10 cards:** Gaza, Kyiv, Bogor, Jerusalem, N. Korea, USA, London, Moscow,
  Bangkok, Berlin — each tagged `[C]` confirmed, `[R]` reported or `[CL]` claim.
- **37 ALSO stories**, a world map with 10 numbered pins (Java drawn — the
  Bogor pin sits on land), a DATE CHECK panel listing 7 stories that are
  *not* 26 November, and a timeline strip.

## How it is built

`gen.py` (PIL, build time) renders `entry.png` (1024×1024, under 1 MiB) with
in-code asserts: full text, no art/text overlap, pins on drawn land, every
story tagged. `main.py` is stdlib-only and copies `entry.png` to
`MAKEFUN_OUTPUT_DIR` for the grader.

## License

MIT — see [LICENSE](LICENSE).
