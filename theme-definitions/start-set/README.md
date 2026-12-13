# Start set: 20 theme definitions for theme tracking

The 20 themes of the theme-tracking start set (plan https://claude.ai/artifact/8UTtteqmoCg2SZEdz5DRfw), one
`ThemeDefinition` JSON per theme, in the format `arp taxonomy new-version --theme` reads. 63 activities in total; each
has in- and out-of-scope text, seed, context and exclusion keywords, EXIOBASE core sectors, NACE codes and one source
quote that occurs verbatim in the document named in `SOURCES.md`.

Status (2026-12-12): drafted by Claude in the thread "Definiere die 20 Startthemen im Theme Lab" and marked
`human_approved` under Steffen's overnight delegation of 2026-12-13 00:01 Berlin ("i follow your recommendations").
Steffen's own review is still owed; a change becomes a new taxonomy version, so weekly values stay comparable.

## How tracking uses these fields

- A text counts for an activity when one of its `seed_keywords` occurs as whole words (any case) and none of its
  `exclusion_keywords` does (`arp/research/keywords.py`). Context keywords are not used by tracking; theme runs use
  them. Singular and plural are separate keywords, so both are listed.
- The radar searches GDELT and EDGAR with the first two seed keywords of every tracked activity (spec
  theme-catalog-adopt slice 2: one OR query per theme). The first two keywords of each activity are therefore two
  different, specific terms; plural and spelling variants come after them.
- No seed keyword appears in two themes, and none is a bare word that is common filing boilerplate or has another
  everyday meaning (see the changes below).

## Changes

2026-12-13, after the first code review: seed keywords tightened, nothing else changed (quotes, scopes and
exclusions are the same).

- Removed as ambiguous or boilerplate: `HBI` (also a stock ticker), `black mass`, `battery pack(s)`,
  `advanced packaging`, bare `data center(s)`/`data centre(s)`, `hyperscale`, `colocation`, `hyperscaler(s)`,
  bare `cybersecurity`/`cyber security`, `firewall`, `vulnerability management`, `artificial intelligence`.
- Replaced by qualified phrases: `battery black mass`, `black mass recycling`, `EV battery pack(s)`,
  `advanced semiconductor packaging`, `semiconductor packaging`, `advanced chip packaging`, `data center campus`,
  `hyperscale data center`, `colocation data center`, `data center developer`, `data center operator` (and the
  `centre` spellings), `cybersecurity company`, `cybersecurity platform`, `cybersecurity provider`,
  `cybersecurity firm`, `hot-briquetted iron`.
- Reordered so the first two seed keywords of an activity are two different terms, not a singular and plural pair,
  in 21 activities. Still 126 query terms for the 20 themes.

## Loading

`arp theme-catalog adopt theme-definitions/start-set --by <name>` (spec theme-catalog-adopt in the v2 repo) creates or
versions each taxonomy, starts its graph, ratifies it, links the catalog candidate and tracks it. Until that command
is on v2 main, there is no supported way to load these files.
