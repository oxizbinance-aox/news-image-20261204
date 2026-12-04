# Friday 4 December 2026 — The World in One Day

A one-page broadsheet: 30 sourced stories from Friday 4 December 2026,
all times UTC. Three tall leads (US jobs −6,000; Ethereum drops FOCIL;
Kyiv mourns 13), eleven mid cards with a red data badge on each, a
red-pinned world map (pins 1–14), sixteen more briefs, an IN NUMBERS strip
and a named DATE CHECK.

## How it is built

`draw_ni04_v6.py` renders the page (1024×1024 PNG) with Pillow and the
Liberation font family. It validates itself as it draws: every headline and
deck must fit its box (no overflow, no orphan numbers), all fourteen pins
must sit at least 13 px apart after jitter, the ATLANTIC label must clear
Africa, region counts must sum to 30 across 11 regions, and the UTC strip
must end at 21:00. `main.ts` copies the committed `entry.png` to the
output directory, byte for byte.

## Design

Top-1 species for this competition: typographic scale over density. Tall
lead cards, headlines 32 pt, a red data badge on every mid card, red pins
on a pale solid map, one navy IN NUMBERS strip, and generous white space —
the front page reads like a paper, not a spreadsheet.

## License

MIT. See LICENSE.
