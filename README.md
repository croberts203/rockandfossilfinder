# Rock and Fossil Finder

Static site, no build step. `tools/enrich.py` refreshes the lookalike tables and home tests on the guide pages. Finds and photos stay in the visitor's browser (`site.js`). AI requests go to the `rock-ai` Supabase function.

- `data/guide.json`: detailed entries. `data/species.json`: IMA mineral list compiled by L. N. Warr (2021), from [georefdatar](https://github.com/abuseki/georefdatar), MIT License, (c) 2022 georefdatar authors.
- `data/*-10m.json`, `data/*-110m.json`: us-atlas and world-atlas (ISC), from US Census Bureau and Natural Earth.
- `lib/`: D3 7.8.5 and topojson-client 3.1.0 (ISC).
- When files change, raise the cache name in `sw.js`.
