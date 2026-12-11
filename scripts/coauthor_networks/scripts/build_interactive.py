"""Step 3 - interactive versions of both figures, as standalone HTML pages for a website.

Reads   data/*.csv (build_dataset.py) and data/network_layout.csv (plot_network.py)
Writes  <site>/assets/coauthors/coauthor_map.html and coauthor_network.html (libraries from CDN),
        which the website's /coauthors/ page embeds; or web/offline/... with --offline
        (libraries embedded, no internet needed). Use --out DIR to write elsewhere.

By default the pages load d3, topojson-client and the world outlines from the jsDelivr CDN
(small files, cached by browsers). With --offline the libraries and map data are embedded,
so the pages work without any network access (about 1.2 MB for the map).
The pages share the website's look (templates/_site.html): fonts, colours, light/dark theme. Inside a
same-origin iframe they follow the site's theme toggle, hide their own title and size the frame to fit:
    <iframe src="/assets/coauthors/coauthor_network.html" style="width:100%;height:1000px;border:0"></iframe>
Run:  python scripts/build_interactive.py [--out DIR] [--offline --libdir node_modules]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import ConvexHull

from common import (DATA, EGO, EGO_INSTITUTION, ROOT, SECTOR_COLOR, THEME_COLOR, THEME_KEYS, THEME_LABEL)

TEMPLATES = Path(__file__).resolve().parent / "templates"
WEB = ROOT / "web"
SITE_OUT = ROOT.parents[1] / "assets" / "coauthors"      # basvanstein.github.io/assets/coauthors
CDN = {
    "d3": "https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js",
    "topojson": "https://cdn.jsdelivr.net/npm/topojson-client@3/dist/topojson-client.min.js",
    "world": "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-50m.json",
}


def clean(v):
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        return None if np.isnan(v) else round(float(v), 5)
    return v


def two_lines(label):
    """Split a label into two lines of similar length at a space."""
    words = label.split()
    best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    return [" ".join(words[:best]), " ".join(words[best:])]


def load():
    people = pd.read_csv(DATA / "coauthors.csv")
    pubs = pd.read_csv(DATA / "publications_clean.csv")
    auth = pd.read_csv(DATA / "authorships.csv")
    pubs = pubs[pubs.include & pubs.kind.ne("edited proceedings")]
    auth = auth[auth.in_network & auth.pub_id.isin(pubs.pub_id) & auth.name.ne(EGO)]
    papers_of = auth.groupby("name")["pub_id"].apply(lambda s: sorted(set(s))).to_dict()
    paper_tbl = {r.pub_id: {"t": r.Title, "y": clean(r.year), "v": r.Publication if isinstance(r.Publication, str) else ""}
                 for r in pubs.itertuples()}
    return people, pubs, auth, papers_of, paper_tbl


def network_data(people, pubs, papers_of, paper_tbl):
    lay = pd.read_csv(DATA / "network_layout.csv").set_index("name")
    edges = pd.read_csv(DATA / "coauthor_edges.csv")
    P = people[people.name.isin(lay.index)].copy()
    nodes = []
    for r in P.itertuples():
        nodes.append({
            "id": r.name, "x": clean(lay.at[r.name, "x"]), "y": clean(-lay.at[r.name, "y"]),
            "n": int(r.n_joint_papers), "th": r.primary_theme,
            "y0": clean(r.first_year), "y1": clean(r.last_year),
            "inst": r.institution_name if isinstance(r.institution_name, str) else "",
            "ctry": r.country if isinstance(r.country, str) else "",
            "tc": {t: int(getattr(r, f"theme_{t}")) for t in THEME_KEYS if getattr(r, f"theme_{t}") > 0},
            "p": papers_of.get(r.name, []),
        })
    E = [{"s": e.source, "t": e.target, "w": int(e.weight)} for e in edges.itertuples()
         if e.source in lay.index and e.target in lay.index]

    # theme hulls (main component core, as in the static figure) + label anchors on a ring
    import networkx as nx
    G = nx.Graph(); G.add_nodes_from(P.name); G.add_edges_from((e["s"], e["t"]) for e in E)
    giant = max(nx.connected_components(G), key=len)
    xy = {n["id"]: np.array([n["x"], n["y"]]) for n in nodes}
    allxy = np.array(list(xy.values()))
    centre = allxy.mean(axis=0)
    radius = float(np.max(np.linalg.norm(allxy - centre, axis=1)) + 0.10)
    angles = np.linspace(0, 2 * np.pi, len(THEME_KEYS), endpoint=False) + np.pi / 2
    paper_themes = pubs["themes"].fillna("").str.split(";")
    themes = []
    for t, a in zip(THEME_KEYS, angles):
        pts = np.array([xy[n] for n in P.name[P.primary_theme == t] if n in giant])
        hull = []
        if len(pts) >= 3:
            c = np.median(pts, axis=0)
            d = np.linalg.norm(pts - c, axis=1)
            core = pts[d <= np.quantile(d, 0.7)] if len(pts) > 6 else pts
            if len(core) >= 3:
                h = core[ConvexHull(core).vertices]
                hc = h.mean(axis=0)
                h = hc + (h - hc) * 1.12 + 0.025 * (h - hc) / np.linalg.norm(h - hc, axis=1, keepdims=True)
                hull = [[clean(x), clean(y)] for x, y in h]
        u = np.array([np.cos(a), -np.sin(a)])          # y is flipped for SVG
        themes.append({
            "key": t, "label": THEME_LABEL[t], "lines": two_lines(THEME_LABEL[t]), "color": THEME_COLOR[t], "hull": hull,
            "lx": clean(centre[0] + u[0] * radius), "ly": clean(centre[1] + u[1] * radius),
            "ux": clean(u[0]), "nPeople": int((P.primary_theme == t).sum()),
            "nPapers": int(paper_themes.map(lambda ts: t in ts).sum()),
        })
    return {"ego": EGO, "nodes": nodes, "edges": E, "themes": themes, "papers": paper_tbl,
            "nPubs": int(len(pubs)), "years": [clean(pubs.year.min()), clean(pubs.year.max())],
            "centre": [clean(centre[0]), clean(centre[1])], "radius": radius}


def map_data(people, pubs, auth):
    inst = pd.read_csv(DATA / "institutions_summary.csv")
    P = people.dropna(subset=["lat"])
    out = []
    for r in inst.itertuples():
        ppl = P[P.institution == r.key].sort_values("n_joint_papers", ascending=False)
        out.append({
            "key": r.key, "name": r.name, "short": r.short, "city": r.city, "country": r.country,
            "lat": r.lat, "lon": r.lon, "sector": r.sector, "nPeople": int(r.n_coauthors),
            "nPapers": int(r.n_joint_papers),
            "people": [[p.name, int(p.n_joint_papers)] for p in ppl.itertuples()],
        })
    return {"ego": EGO, "home": EGO_INSTITUTION, "inst": out, "sectorColor": SECTOR_COLOR,
            "nPeople": int(len(people)), "nPubs": int(len(pubs)),
            "nCountries": int(inst.country.nunique()), "nMissing": int(people.lat.isna().sum())}


def render(template, data, offline, libdir):
    html = (TEMPLATES / template).read_text(encoding="utf-8")
    if offline:
        lib = Path(libdir)
        scripts = "".join(f"<script>{(lib / p).read_text(encoding='utf-8')}</script>\n" for p in
                          ("d3/dist/d3.min.js", "topojson-client/dist/topojson-client.min.js"))
        world = (lib / "world-atlas/countries-50m.json").read_text(encoding="utf-8")
        scripts += f"<script>window.WORLD_DATA={world};</script>\n"
    else:
        scripts = (f'<script src="{CDN["d3"]}"></script>\n<script src="{CDN["topojson"]}"></script>\n'
                   f'<script>window.WORLD_URL="{CDN["world"]}";</script>\n')
    html = html.replace("<!--SITE-->", (TEMPLATES / "_site.html").read_text(encoding="utf-8"))
    html = html.replace("<!--LIBS-->", scripts)
    return html.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def main(offline=False, libdir="node_modules", out=None):
    people, pubs, auth, papers_of, paper_tbl = load()
    out = Path(out) if out else WEB / "offline" if offline else SITE_OUT
    out.mkdir(parents=True, exist_ok=True)
    (out / "coauthor_network.html").write_text(
        render("network.html", network_data(people, pubs, papers_of, paper_tbl), offline, libdir), encoding="utf-8")
    (out / "coauthor_map.html").write_text(
        render("map.html", map_data(people, pubs, auth), offline, libdir), encoding="utf-8")
    for f in ("coauthor_network.html", "coauthor_map.html"):
        print(f"wrote {out / f} ({(out / f).stat().st_size / 1024:.0f} kB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="embed d3/topojson/world outlines in the HTML")
    ap.add_argument("--libdir", default="node_modules", help="folder with npm packages d3, topojson-client, world-atlas")
    ap.add_argument("--out", help="output folder (default: the website's assets/coauthors/)")
    a = ap.parse_args()
    main(a.offline, a.libdir, a.out)
