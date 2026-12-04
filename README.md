# Friday 4 December 2026 — The World in One Day

[![make.fun](https://make.fun/api/badge/competition/news-image-20261204)](https://make.fun/c/news-image-20261204)
[![make.fun](https://make.fun/api/badge/competition/news-image-20261204/submissions)](https://make.fun/c/news-image-20261204)
[![make.fun](https://make.fun/api/badge/competition/news-image-20261204/prize)](https://make.fun/c/news-image-20261204)

One page that sums up Friday 4 December 2026: Kyiv's day of mourning,
a new Hormuz mine claim, and Bitcoin's two-year low — plus 43 more
stories from every inhabited continent. Every story on this page
happened, or was first reported, on 4 December 2026 in some time zone;
the footer names the big stories from other days that were left out on
purpose, and the things that were not yet known when the page went to
press.

Bounty: [Sum up 4 December's world news in one image](https://make.fun/c/news-image-20261204)
— entries close 6 Dec 2026 07:00 WIB, results 20 Dec 2026.

## How to read it

- **Masthead + deck:** the three biggest stories of the day.
- **Friday in numbers:** six figures that carry the day — 13+ dead in
  Kyiv, Bitcoin −14%, a record 3,834 flu patients a day in England,
  40–41°C in western Sydney, Sindarov 5–3 over Gukesh, 2,800 shelters
  flooded in Gaza.
- **The day in UTC:** eight moments from 00:42 to 21:00, so the page
  stays honest about what happened when.
- **3 leads + 10 mid cards:** every card is a *result* — a mourning
  observed, a claim made, a vote taken, a record set, a return
  completed. No previews, no polls. Each card carries a red punch
  banner, a claim badge (CONFIRMED / OFFICIAL / CLAIM) and a named
  source.
- **Also on Friday 4 December:** 33 more sourced briefs in three
  columns, each with its source.
- **Where it happened:** a world map with 13 numbered pins — one per
  card — and a legend naming every place.
- **Date check:** the footer lists the neighbouring days' stories that
  were deliberately left out (India's quota bills, Huang's Senate
  hearing, the Çorum quake, Nepal's 3,915, Buffett, the Glasgow tanker,
  the UAE's Quad exit, Japan's jet scramble, the Nvidia subpoena) and
  what was not yet known at press time.

## Density (the trio — all three counts agree)

- **46 stories** = 13 cards + 33 ALSO briefs.
- **11 regions** = Europe 8, N. America 8, Africa 6, E. Asia 5,
  Oceania 5, Global 4, LatAm 4, M. East 2, UK 2, S. Asia 1, SE Asia 1 —
  the pills sum to 46.
- **31 fields** across the 46 stories, from WAR and CLIMATE to CHESS
  and CYBER.
- **13 map pins** = the 13 cards, each pinned where its story happened.

## The 46 stories

### Leads
1. Kyiv holds Day of Mourning as Zelenskyy seeks interceptors — BBC, Al Jazeera
2. Tehran claims more tankers hit sea mines in Hormuz — Al Jazeera, Reuters
3. Bitcoin sinks below $51,000 in two-year low rout — Reuters, WSJ

### Mid cards
4. Kim Jong Un returns home after China state visit — KCNA, Yonhap
5. Senate votes to subpoena Lutnick over Nvidia chips — Reuters, AP
6. General strike halts rail, transport & schools in Italy — Reuters, AP
7. England hits record early-Dec flu admissions — Guardian, NHS
8. Extreme heatwave bakes western Sydney past 40°C — BOM, Guardian
9. UN condemns Darfur drone strike on aid house — UN, Al Jazeera
10. Opposition leader González returns from exile — AP, Al Jazeera
11. Gukesh trails Sindarov 3–5 entering Game 9 — FIDE, Times of India
12. Gaza floods drown boy; 2,800 shelters hit — UN, Guardian
13. Strongest El Niño on record to peak in Dec–Jan — WMO, Le Monde

### Also on Friday 4 December
14. Trump signs permitting law — AP · 15. EU checks ~670 shadow ships — EU ·
16. Seoul shares jump on chips — Yonhap · 17. Korea fines 15 airlines — Yonhap ·
18. Monash IVF data stolen — ABC · 19. NZ to chair UAE CPTPP talks — RNZ ·
20. Ex-NASA worker admits theft — AP · 21. Dhaka urges Ganga talks — Hindu ·
22. Japan face Colombia U-17 — FIFA · 23. S. Africa U-17 open defence — SAFA ·
24. UNEP: progress stalled — UNDP · 25. Māori word 'most beautiful' — RNZ ·
26. UNESCO backs Algeria reserve — UN · 27. Senegal boat: 100 feared dead — AJ ·
28. Borno reprisals kill 52 — AJ · 29. Congo rolls out Ebola jabs — UN ·
30. Salvador tries 563 suspects — AP · 31. Colombia exports jump 19.1% — DANE ·
32. Argentina poverty 43.4% — INDEC · 33. Canada presses US on tariffs — AP ·
34. EU offers €90bn frozen assets — EU · 35. 91 nations: return children — UN ·
36. Norway to axe Nobel chief — NRK · 37. Estonia shuts Russia border — ERR ·
38. UK asylum 'could cost £1bn' — BBC · 39. Korea EV push: 2m by 2030 — Seoul ·
40. Bolton sentencing due today — DOJ · 41. US jobs report due 13:30 UTC — BLS ·
42. Witkoff meets Ukrainians — AP · 43. Fiji water crisis deepens — Fiji ·
44. Le Pen Palestine U-turn vow — AFP · 45. Fort Hood gunman seeks halt — AP ·
46. Japan ends Sama-Sama role — wires

## Build

`draw_ni04_v2.py` draws `entry.png` (1024×1024) with Pillow only — no
network, no clock, no randomness. The script measures every text block
before drawing it and aborts the build on any overflow, so a clipped
deck can never ship. Two runs produce byte-identical output
(verified: same sha256 twice).

`main.ts` (Node 22) copies `entry.png` to `$MAKEFUN_OUTPUT_DIR`
(default `out/`), resolving all paths from its own location — it works
from any working directory — and verifies the copy landed byte-complete.

Run it:

```sh
python3 draw_ni04_v2.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Sources

Reuters, AP, BBC, Al Jazeera, Guardian, Yonhap, KCNA, UN, WMO, BLS,
NHS, BOM, FIDE, Times of India, EU, ABC, RNZ, Hindu, FIFA, SAFA, UNDP,
DANE, INDEC, NRK, ERR, Seoul, DOJ, Fiji, AFP, and wires. Scenes are
editorial illustrations, not photographs.

## License

MIT — see `LICENSE`.
