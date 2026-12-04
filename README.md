# news-image-20261204 — Friday 4 December 2026: The World in One Day (v5)

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204) [![make.fun rank](https://make.fun/badge/news-image-20261204/oxizbinance-aox/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204) [![make.fun reward](https://make.fun/badge/news-image-20261204/oxizbinance-aox/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

**Bounty:** [Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204) — $100 pot, round opened 4 Dec 2026 07:00 WIB, deadline 6 Dec 2026 00:00 UTC.

![Friday 4 December 2026 — The World in One Day](entry.png)

One 1024×1024 broadsheet front page summing up Friday 4 December 2026: **29 stories, 10 regions (no region above 5)**. A big serif masthead with a red deck line, a 6-number IN NUMBERS strip (with the jobs arithmetic: −6,000 vs +90,000 expected, 78,000 revised away), an 8-slot UTC strip running 00:00–21:00, 3 tall illustrated leads with red banners and a why-it-matters line, 10 illustrated mid cards — every main card a result with one red data badge, one claim pill and a named source — a pale full-width world map with 13 numbered red pins (every pin verified on land from its latitude/longitude, Europe cluster resolved), 16 more briefs in AND ALSO, and a DATE CHECK footer naming what was deliberately left out and what was not yet known.

## How it was made

Drawn fresh in-session with Pillow (`draw_ni04_v5.py`, deterministic — two renders share one sha256: `145ddff7b31a59cbf5f51a45034fa99e8e1f60c485b6809410795827341ff27a`). `main.ts` copies `entry.png` to the output directory and gates on a real PNG header, 1024×1024 and under 1 MiB (185,662 bytes). No AI image generator, no stock photos: every scene is flat-colour vector drawn in code, and a built-in validator fails the render on any clipped or overflowing text, any pin off land, or any story count that does not add up to 29.

## The 3 leads

1. **US sheds 6,000 jobs in shock November report** — Payrolls fall vs +90,000 expected; jobless 4.0%; revisions cut 78,000. Fed hike due 9 Dec. (BLS · REUTERS)
2. **Kyiv mourns 13 dead as mall strikes hit third day** — Four killed at Obolon mall; Germany sends more IRIS-T after a drone falls near its embassy. (BBC · GUARDIAN)
3. **Five killed in Sarov nuclear arms fire** — Blaze in a non-nuclear area, officials say; radiation normal; the cause is unexplained. (BBC · AL JAZEERA)

## The 10 mids

4. Strongest El Niño on record to peak in Dec–Jan — WMO: seas 3.8°C above normal; 49m more face hunger by 2027. (WMO · UN) · 5. 62 killed in Papua riots, 11,000 flee. (REUTERS · AL JAZEERA) · 6. Three gas carriers hit mines in Hormuz. (AL JAZEERA · REUTERS) · 7. Huang admits Nvidia chips smuggled to China. (BBC · EURONEWS) · 8. Nepal declares 3,915 flood-missing dead. (AP · BBC) · 9. Yoon's jail term cut to 23 years. (YONHAP · REUTERS) · 10. India hikes repo rate to 6%. (RBI · REUTERS) · 11. Bitcoin sinks below $52,000 to two-year low. (REUTERS · WSJ) · 12. Gaza floods swamp 2,800 shelters. (UN · BBC) · 13. González returns to Venezuela after exile. (BBC · NPR)

## ALSO (14–29)

Russia summons UK, French envoys · Rubio: Ukraine war could spread · Houthi missile targets Riyadh · Trump signs 63 pardons · DoorDash hacked by AI · Canada to miss climate targets · Somalia cholera at yearly high · Haiti–El Salvador base secured · Russia builds up near Finland · Senegal boat: 100 feared dead · Nikkei −2.7% on OpenAI miss · Gold −2.7%, oil −2.4% · OpenAI missing revenue targets · Argentina poverty 43.4% · Kazakhstan holds rate at 15.75% · Prakash 100m IM record 54.37.

## Sources

BLS · Reuters · AP · BBC · Al Jazeera · Guardian · Yonhap · KCNA · UN · WMO · NHS · BOM · RNZ · PTI · RBI · NPR · Euronews. All stories first reported 4 Dec 2026 (any time zone). The DATE CHECK footer names what was left out and why: 3 Dec — Chess Game 8 draw, Gukesh–Sindarov · 3 Dec — Houthi claims on Saudi sites · 2 Dec — Uzbekistan renames Sirdaryo 'Turan'. Not yet known at press time: Chess Game 9 result · Duterte testimony outcome · Fed decision, 9 Dec.

## Run

```sh
python3 draw_ni04_v5.py        # renders entry.png (validator fails on any clipped text)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## License

MIT — see [LICENSE](LICENSE).
