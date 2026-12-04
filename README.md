# news-image-20261204 — Friday 4 December 2026: The World in One Day (v4)

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204) [![make.fun rank](https://make.fun/badge/news-image-20261204/oxizbinance-aox/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204) [![make.fun reward](https://make.fun/badge/news-image-20261204/oxizbinance-aox/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

**Bounty:** [Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204) — $100 pot, round opened 4 Dec 2026 07:00 WIB, deadline 6 Dec 2026 00:00 UTC.

![Friday 4 December 2026 — The World in One Day](entry.png)

One 1024×1024 broadsheet front page summing up Friday 4 December 2026: **31 stories, 13 regions (Europe most, 5)**. Big serif masthead + red deck, a 6-number IN NUMBERS strip (with the Kyiv arithmetic), an 8-slot UTC daypart strip (00:00–21:00), 3 tall illustrated leads with red banners and a why-it-matters line, 10 illustrated mid cards — every main card a result with one badge pill and a named source — a navy world map with 13 numbered red pins + full legend, 18 more briefs in AND ALSO, and a DATE CHECK footer naming what was deliberately left out and what was not yet known.

## How it was made

Drawn fresh in-session with Pillow (`draw_ni04_v4.py`, deterministic — two renders share one sha256: `204371672d06dee552d3a423d2f1e8d3b8219a09a7c513c06368dc6b90a7bdbc`). `main.ts` copies `entry.png` to the output directory and gates on 1024×1024 and under 200 KB (87,217 bytes). No AI image generator, no stock photos: every scene is flat-colour vector drawn in code, and a built-in validator fails the render on any clipped or overlapping text.

## The 3 leads

1. **Kyiv mourns 13 dead as Zelensky seeks interceptors** — Mourning after three days of strikes killed 13+ in Kyiv, four at an Obolon mall. (BBC · AL JAZEERA · GUARDIAN)
2. **Strongest El Niño on record to peak in Dec–Jan** — WMO: seas 3.8°C above normal in Jan, past 2015–16's 2.6°C. It lasts to Mar 2027. (WMO · UN)
3. **Tehran claims more tankers hit sea mines in Hormuz** — IRGC: a tanker caught fire after hitting a mine on a covert exit; not verified. (AL JAZEERA · REUTERS)

## The 10 mids

4. Bitcoin holds above $50k — −14% in two days: $59,000 → $51,000. (REUTERS · WSJ) · 5. 62 killed in Papua riots, police say. (REUTERS) · 6. Yoon's jail term cut to 23 years. (YONHAP · REUTERS) · 7. Senate subpoenas Lutnick. (REUTERS · AP) · 8. General strike halts Italy's rail. (REUTERS · AP) · 9. England flu admissions record. (GUARDIAN · NHS) · 10. Sydney heatwave tops 40°C in west. (BOM · GUARDIAN) · 11. Gaza floods hit 2,800 shelters. (UN · GUARDIAN) · 12. Kim returns home from China visit. (KCNA · YONHAP) · 13. Germany rushes IRIS-T to Ukraine. (REUTERS)

## ALSO (14–31)

Taneco refinery hit · Russia: 918 drones downed · Kazakhstan holds 15.75% · González returns from exile · Argentina poverty 43.4% · Darfur strike hits aid house · Congo rolls out Ebola jabs · Senegal boat: 100 feared dead · Adani slum-bid fails · RBI hikes repo rate by 50 bps · Trump signs permitting law · EU checks ~670 shadow ships · Estonia shuts Russia border · Guterres: clear Gaza aid · Gold $3,750, silver $46.5 · SoftBank whipsaws −15% · NZ to chair UAE-CPTPP talks · Prakash 100m IM record 54.37.

## Sources

Reuters · AP · BBC · Al Jazeera · Guardian · Yonhap · KCNA · UN · WMO · NHS · BOM · RNZ · PTI · Interfax · ERR · RBI · EU. All stories first reported 4 Dec 2026 (any time zone). The DATE CHECK footer names what was left out and why: 3 Dec — Bitcoin crash below $50,800 · 3 Dec — Game 8 draw, Gukesh-Sindarov · 3 Dec — Houthi claims on Saudi sites · 2 Dec — Uzbekistan to rename Sirdaryo 'Turan'. Not yet known at press time: US jobs report, 13:30 UTC · Chess Game 9 result · Duterte testimony outcome.

## Run

```sh
python3 draw_ni04_v4.py        # renders entry.png (validator fails on any clipped text)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## License

MIT — see [LICENSE](LICENSE).
