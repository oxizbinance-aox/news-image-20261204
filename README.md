# news-image-20261204 — Friday 4 December 2026: The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204) [![make.fun rank](https://make.fun/badge/news-image-20261204/oxizbinance-aox/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204) [![make.fun reward](https://make.fun/badge/news-image-20261204/oxizbinance-aox/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

**Bounty:** [Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204) — $100 pot, round opened 4 Dec 2026 07:00 WIB, deadline 6 Dec 2026 00:00 UTC.

![Friday 4 December 2026 — The World in One Day](entry.png)

One 1024×1024 front page summing up Friday 4 December 2026: **45 stories, 13 regions, 31 fields**. Masthead + red deck, region pills, a 7-number strip (with the lead arithmetic), a 7-slot UTC timeline (latest slot 21:00 UTC), 3 illustrated leads, 10 illustrated mid cards — every main card a result with one badge pill and a named source — 32 more stories in ALSO, a numbered world map (pins 1–13 + full legend), and a DATE CHECK footer naming what was deliberately left out and what was not yet known.

## How it was made

Drawn fresh in-session with Pillow (`draw_ni04.py`, deterministic — two renders share one sha256: `423a4fa029783215121e16d0b8245a50ac1405800a8dae4a3ee65c74c359e3fc`). `main.ts` copies `entry.png` to the output directory and gates on 1024×1024 and under 200 KB (93,315 bytes). No AI image generator, no stock photos: every scene is flat-colour vector drawn in code.

## The 3 leads

1. **Senate votes to subpoena Lutnick over Nvidia chips** — Banking Committee votes unanimously after grilling Huang for 3 hours; Lutnick must testify 17 Dec. (USA TODAY · WSJ)
2. **WMO: strongest El Niño on record to peak Dec–Jan** — November ran 2.05°C above pre-industrial, the first month past 2°C; Pacific seas 3.7°C above normal. (WMO · LE MONDE)
3. **India passes women's quota and delimitation bills** — Both Houses pass 3 bills; one-third of seats reserved for women. (PTI · JAGRAN JOSH)

## The 10 mids

4. Çorum 5.5 quake shakes Ankara (AFAD · REUTERS) · 5. Sindarov holds Game 8, leads 5–3 (CHESS.COM · FIDE) · 6. UN seeks $2.8bn as famine risk rises (UN) · 7. EVs outsell hybrids in November (GERMAN MEDIA) · 8. Asylum plans 'could cost £1bn' (REFUGEE COUNCIL) · 9. Russia summons French and British envoys (EU ISSUE) · 10. AI Riemann proof stirs $1m prize question (KOREA NEWS) · 11. ADB approves $350m for schools (ADB) · 12. Korea to build 2m EVs by 2030 (KOREA NEWS) · 13. CIDH condemns murder of journalist Tomás Beltrán (IACHR)

## ALSO (14–45)

US payrolls due 13:30 UTC · Lutnick to testify 17 Dec · Québec eviction bill · Wells death probe · Guayaquil 397 ballots · Israel–Lebanon talks · Egypt peace pledge · Sweden–India partnership · Romania: Dan rejects corruption spin, 20 clinic checks, 18% emigrate · Norway Nobel panel chief · Torino FC 120 · Newcastle 2–1 Man Utd · Brentford 1–1 Arsenal · Aston Villa 2–1 Everton · Chelsea beat Palace · Kenya IEBC case · Nepal Valley Vision 2040 · CAT answer key · Gagan Narang IOA · Indonesia bullying / KPK Anti-Corruption Day · Fiji disaster · Chess Game 9 Friday 14:00 UTC · 2026 warmest / 2027 may top it · Pacific depths 8°C above normal · Nvidia board subpoena · Huang admits smuggling · Nvidia 3 compliance posts · Kennedy: Bessent, Rubio must testify · El Niño 100% to Mar, 80% to May.

## Sources

USA Today · WSJ · WMO · Le Monde · PTI · AFAD · Reuters · Chess.com · FIDE · UN · Jagran Josh · Refugee Council · EU Issue · Korea News · ADB · IACHR. All stories first reported 4 Dec 2026 (any time zone). The DATE CHECK footer names what was left out and why: Kim's Beijing visit ended 3 Dec · Kyiv strikes counted 3 Dec · Alaska 7.4 quake 29–30 Nov · Mexico 6.8 quake 30 Nov · Myanmar bus crash 29 Nov · UAE left Sudan Quad 2 Dec · Nepal toll 5,366 declared 3 Dec · Spain voted 29 Nov. Not yet known at press time: US payrolls (13:30 UTC) · Chess Game 9 result · Lutnick testimony (17 Dec).

## Run

```sh
python3 draw_ni04.py          # renders entry.png (validator fails on any clipped text)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## License

MIT — see [LICENSE](LICENSE).
