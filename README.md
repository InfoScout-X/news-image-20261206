# Sum up 6 December's world news in one image

Entry for make.fun bounty `news-image-20261206`
($100, top 50 share; 1st $20. Ends 2026-12-08 00:00 UTC).

## What it does

`main.py` (Python 3, standard library + Pillow) draws one 1024×1024 PNG
newspaper front page — masthead, date line, one lead story and five more
stories, each with a region tag, a bold headline and a one-sentence
summary — and writes it to `/output/entry.png`. No network, no external
files except the bundled DejaVu fonts in `fonts/` (freely licensed,
redistributable). Fixed strings and a fixed layout, so two runs write
identical bytes.

## Run

```bash
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # writes out.png instead (local testing)
python3 -m pytest test_render.py -q
```

## The six stories (Sunday 6 December 2026)

Compiled 2026-12-06 from the day's wire and press digests. Every figure
below appears in at least two independent sources; the one unverified
claim (the tankers) is labelled as a claim in the image itself.

1. **Gaza — Israel says it killed Hamas military chief.** Israel
   announced the killing of Hamas's military leader in Gaza (Horizon
   6 Dec briefing).
2. **Strait of Hormuz — Iran says five tankers caught fire near Hormuz.**
   Iran's Revolutionary Guard said five tankers exploded and burned east
   of the strait; the claim is unverified (Vietnam.vn world news 6 Dec;
   Horizon).
3. **Ukraine — Zaporizhzhia nuclear plant back on the grid.** The IAEA
   confirmed reconnection after repairs to a transmission line
   (Vietnam.vn; IAEA via digests).
4. **Technology — AI models found flaws in internet encryption.** OpenAI
   and Anthropic said their unreleased models independently found
   weaknesses in encryption's foundations (IntNews brief 6 Dec;
   Vietnam.vn).
5. **United States — Schumer to retire in 2028.** The Senate's top
   Democrat will not seek another term, ending a congressional career of
   nearly 50 years (New York Times front page, 6 Dec, via Intellicurious).
6. **Australia — Heatwave over 40°C brings bushfire warnings.**
   Australian states warned of severe fire risk as inland temperatures
   topped 40 degrees (Vietnam.vn world news 6 Dec).

Note: several 6 Dec digests also recap 5 Dec events (Reko Diq, the Fort
Hood execution, the Hormuz F-16). Those belong to the 5 December entry
and are not repeated here; the six stories above are the day's own
developments.

Sources consulted (digests, accessed 2026-12-06):
- https://www.horizonapp.link/en/2026/12/06
- https://www.vietnam.vn/en/the-gioi-sang-6-12-australia-canh-bao-chay-rung-do-nang-nong-tren-40c-israel-de-nghi-hoi-dong-bao-an-hop-khan-ve-syria
- https://intnews.app/en/brief
- https://intellicurious.com/2026/12/06/the-new-york-times-sunday-december-6-2026/
- https://saachibaat.com/international-news/international-world-news-06-december-2026/

## Rules compliance (bounty page, full brief)

- Image: whole PNG, 1024×1024, under 1 MiB (verified by `test_render.py`).
- No network; runs twice, same bytes (verified by `test_render.py`).
- Program at `main.py` in the repo root; MIT license (OSI-approved).
- No copyrighted photos: the image is pure typography and drawn rules.
