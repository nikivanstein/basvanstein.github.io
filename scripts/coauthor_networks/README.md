# Co-author networks: Niki van Stein

Reproducible pipeline: Google Scholar export → curated dataset → two figures.

```
pip install -r requirements.txt
python scripts/build_dataset.py   # 1. clean data  -> data/*.csv
python scripts/plot_map.py        # 2a. world map  -> figures/coauthor_map.{png,pdf,svg}
python scripts/plot_network.py    # 2b. theme graph -> figures/coauthor_network.{png,pdf,svg}
```
Or run `bash run_all.sh`, which also rebuilds the website pages (see below). The map downloads Natural Earth country outlines (public domain) once into `cache/`.
The scripts are deterministic, so the same inputs give the same figures.

## Files

| File | What it is | Edit it? |
|---|---|---|
| `data/raw/scholar_publications.csv` | Scholar export (as given) | replace with a new export to update |
| `data/raw/scholar_coauthors.txt` | Scholar co-author panel (copy-paste) | replace to update |
| `data/institutions.csv` | one row per lab or company: name, short label, city, country, lat/lon, sector | **yes**: add institutions here |
| `data/coauthor_affiliations.csv` | person → institution key, plus `affiliation_source` (scholar / known / assumed) and `confidence` | **yes**: fix rows marked `low` / "verify" |
| `scripts/build_dataset.py` → `CURATION` | dropped duplicates and non-authored items, removed spurious editor-authors, field fixes, name aliases | yes, when Scholar adds noise |
| `scripts/common.py` → `THEMES` | the 8 research themes as title-keyword regexes (ordered; the first match wins ties) | yes, to retune themes |
| `data/publications_clean.csv` | every paper with an `include` flag, a `note` saying why a paper was dropped, `kind`, `themes` and `primary_theme` | generated |
| `data/authorships.csv` | paper × author (long format) with canonical names | generated |
| `data/coauthors.csv` | **main table**: one row per co-author, with joint papers, first and last year, theme counts, dominant theme, name variants, Scholar affiliation, curated institution and coordinates | generated |
| `data/coauthor_edges.csv` | co-author ↔ co-author pairs with the number of shared papers and their ids | generated |
| `data/institutions_summary.csv` | per institution: number of co-authors, joint papers, names | generated |
| `data/network_layout.csv` | node x/y of the network figure (for Gephi or for reuse) | generated |
| `data/unmatched_coauthors.txt` | co-authors still without a location | check after every build |

## On the website (nikivanstein.nl/coauthors/)

This folder lives in the website repository. The page `_pages/coauthors.md` (URL `/coauthors/`) embeds the two
interactive graphs from `assets/coauthors/`, which `scripts/build_interactive.py` writes.

**Updating after new papers**

1. Export your Google Scholar publications again and replace `data/raw/scholar_publications.csv`
   (and `data/raw/scholar_coauthors.txt` if the co-author panel changed).
2. Run the pipeline from the repository root:
   ```
   pip install -r scripts/coauthor_networks/requirements.txt
   bash scripts/coauthor_networks/run_all.sh
   ```
3. Check `data/unmatched_coauthors.txt`: a new co-author without a location needs a row in
   `data/coauthor_affiliations.csv` (and, for a new lab or company, one in `data/institutions.csv`). Run again.
4. Commit `data/` and `assets/coauthors/`. The static figures (`figures/`) are not committed; they are regenerated.

**The pages**

- `coauthor_network.html`: the theme network. Scroll to zoom, drag to pan, hover a co-author for institution, theme mix
  and recent joint papers; click to pin a panel with every joint paper and their own co-authors. Theme chips (or the
  theme boxes) highlight one theme; the search box flies to a person.
- `coauthor_map.html`: the institution map with World / Europe / Netherlands buttons, sector filters, hover for the
  people at each institution, click to pin the list.

Both take the website's look from `scripts/templates/_site.html`: the Geist font, the site's colour tokens and its
light and dark theme. Inside the `/coauthors/` page (a same-origin iframe) they follow the site's theme toggle, hide their
own title and set the iframe's height to fit. Opened on their own, they follow the visitor's saved theme or system setting.
The map's sector colours are the site's navy/cyan, green and orange; the 8 theme colours stay the colour-blind-safe
palette of the static figures, lifted a little in the dark theme. Edit the page templates in `scripts/templates/`.

The pages load d3, topojson-client and the world outlines from cdn.jsdelivr.net. For a copy that needs no internet,
run `npm install d3@7 topojson-client@3 world-atlas@2` and then
`python scripts/build_interactive.py --offline --libdir node_modules`, which writes `web/offline/` (~1 MB each).
`--out DIR` writes the pages somewhere else.

## Curation decisions (worth a glance)
- Name variants are merged, for example Bas/Niki van Stein, Bäck/Back/Bäeck/THW Bäck, and Kononova/AV Kononova/V. Kononova.
- 14 records were dropped: duplicates, broken records, one event overview, one paper Scholar mis-attributed (the hypervolume paper), and two supervised theses. The reason for each is in the `note` column.
- The three IJCCI proceedings volumes are kept as `edited proceedings` but left out of the networks, because co-editors are not co-authors. To include them, change `in_network` in `build_dataset.py`.
- The IJCCI editors that Scholar merged into the author lists of *TeVAE* and *Impact of Spatial Transformations* were removed.
- TX-Gen's year is corrected from 2019 to 2025.
- Two Thomaser papers do not list the ego (Scholar truncated the author list). They are kept and marked `ego_listed=False`.
- Each co-author is placed at their **current** primary affiliation (as on Scholar), not their affiliation at the time of the paper.
- 62 affiliations are marked `assumed`, mostly students placed at Leiden and industry partners inferred from the paper topic. Rows with confidence `low` should be checked.
- Marc Eric Vogt has no location yet: add an institution for him.

## Customising
- Network labels: `python scripts/plot_network.py --min-label 3` labels more names; `--seed` gives an alternative layout.
- Colours: `PALETTE` / `SECTOR_COLOR` in `common.py`. These are validated colour-blind-safe categorical colours in a fixed order.
- Map zooms: the `europe` and `nl` extents in `plot_map.py`. Hand-placed labels for crowded spots are in `LABEL_OFFSETS`.
