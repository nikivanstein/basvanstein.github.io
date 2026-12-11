#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python scripts/build_dataset.py
python scripts/plot_map.py
python scripts/plot_network.py
python scripts/build_interactive.py            # ../../assets/coauthors/*.html for the website (d3 from CDN)
# python scripts/build_interactive.py --offline --libdir node_modules   # self-contained, see README
