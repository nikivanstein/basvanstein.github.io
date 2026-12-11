"""Step 2a - co-author institutions on a world map (world + Europe + Netherlands zoom).

Reads  data/institutions_summary.csv  (made by build_dataset.py)
Writes figures/coauthor_map.{png,pdf,svg}

The country outlines are Natural Earth 1:50m (public domain); downloaded once into cache/.
Run:  python scripts/plot_map.py
"""
from __future__ import annotations

import json
import urllib.request

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from adjustText import adjust_text
from matplotlib.collections import PolyCollection
from matplotlib.lines import Line2D

from common import CACHE, DATA, EGO, EGO_INSTITUTION, FIG, GRID, SECTOR_COLOR, TEXT, TEXT2

NE_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
          "ne_50m_admin_0_countries.geojson")
LAND, BORDER, SEA = "#eceef1", "#ffffff", "#ffffff"
EGO_COLOR = "#1f2328"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "svg.fonttype": "none",
                     "pdf.fonttype": 42})


def load_countries():
    path = CACHE / "ne_50m_admin_0_countries.geojson"
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        urllib.request.urlretrieve(NE_URL, path)
    gj = json.loads(path.read_text(encoding="utf-8"))
    polys = []
    for f in gj["features"]:
        g = f["geometry"]
        rings = g["coordinates"] if g["type"] == "Polygon" else [p[0] for p in g["coordinates"]]
        if g["type"] == "Polygon":
            rings = [rings[0]]
        polys += [np.asarray(r) for r in rings]
    return polys


def bezier(p0, p1, bend=0.18, n=60):
    """Quadratic curve between two lon/lat points, bowed to the left of travel."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    mid, d = (p0 + p1) / 2, p1 - p0
    ctrl = mid + bend * np.array([-d[1], d[0]])
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * ctrl + t ** 2 * p1


def size_of(n):            # marker area in pt^2, ∝ joint papers
    return 18 + 26 * np.asarray(n, float)


# Hand-placed label offsets (points) for crowded spots; anything not listed is placed by adjustText.
LABEL_OFFSETS = {
    "tudelft": (-8, -16, "right"), "tno": (10, -12, "left"), "vu": (12, -2, "left"),
    "cwi": (-8, 12, "right"), "esc": (10, 10, "left"), "klm": (10, -14, "left"),
    "cjob": (-10, 6, "right"), "wur": (-6, 12, "right"), "keygene": (8, -12, "left"),
    "asml": (10, 0, "left"),
    "astar": (12, 10, "left"), "ntu": (-12, 6, "right"), "nus": (12, -10, "left"),
}


def draw_panel(ax, polys, inst, home, extent, label_filter, fontsize=7.5, bend=0.18, lw_scale=1.0,
               manual_labels=False, arcs_to_outside=True):
    x0, x1, y0, y1 = extent
    ax.add_collection(PolyCollection(polys, facecolor=LAND, edgecolor=BORDER, linewidth=0.6, zorder=0))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    # 'datalim' lets the map fill its grid cell instead of leaving white margins
    ax.set_aspect(1 / np.cos(np.deg2rad((y0 + y1) / 2)), adjustable="datalim")
    ax.set_facecolor(SEA)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(GRID); s.set_linewidth(0.8)

    others = inst[inst.key != EGO_INSTITUTION].sort_values("n_joint_papers")
    inside = others.lon.between(x0, x1) & others.lat.between(y0, y1)
    for _, r in (others if arcs_to_outside else others[inside]).iterrows():
        xy = bezier((home.lon, home.lat), (r.lon, r.lat), bend=bend)
        ax.plot(xy[:, 0], xy[:, 1], color=SECTOR_COLOR[r.sector], alpha=0.45,
                lw=lw_scale * (0.6 + 0.55 * np.sqrt(r.n_joint_papers)), solid_capstyle="round", zorder=1)
    if not arcs_to_outside:          # zoom panel: hide points that fall outside the zoom box
        others = others[inside]
        inside = inside[inside]
    ax.scatter(others.lon, others.lat, s=size_of(others.n_joint_papers), c=others.sector.map(SECTOR_COLOR),
               edgecolor="white", linewidth=1.0, zorder=3)
    ax.scatter([home.lon], [home.lat], s=220, marker="*", c=EGO_COLOR, edgecolor="white", linewidth=0.8, zorder=4)

    inview = others[inside]
    lab = inview[inview.apply(label_filter, axis=1)]
    texts = []
    for _, r in lab.iterrows():
        txt = r.short if r.n_coauthors == 1 else f"{r.short} ({r.n_coauthors})"
        box = dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.8)
        if manual_labels and r.key in LABEL_OFFSETS:
            dx, dy, ha = LABEL_OFFSETS[r.key]
            ax.annotate(txt, (r.lon, r.lat), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center",
                        fontsize=fontsize, color=TEXT, bbox=box, zorder=5,
                        arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.4, shrinkA=0, shrinkB=4))
        else:
            texts.append(ax.text(r.lon, r.lat, txt, fontsize=fontsize, color=TEXT, zorder=5, bbox=box))
    if texts:
        adjust_text(texts, ax=ax, x=list(inview.lon) + [home.lon], y=list(inview.lat) + [home.lat],
                    force_text=(0.3, 0.45), force_static=(0.3, 0.45), force_pull=(0.08, 0.08),
                    expand=(1.08, 1.25), max_move=None, iter_lim=2000, min_arrow_len=3,
                    arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.4))
    return ax


def main():
    inst = pd.read_csv(DATA / "institutions_summary.csv")
    people = pd.read_csv(DATA / "coauthors.csv")
    pubs = pd.read_csv(DATA / "publications_clean.csv")
    polys = load_countries()
    home = inst.set_index("key").loc[EGO_INSTITUTION]

    fig = plt.figure(figsize=(15, 15.5), facecolor="white")
    gs = fig.add_gridspec(2, 2, height_ratios=[5.4, 7.2], width_ratios=[1.55, 1], hspace=0.035, wspace=0.025,
                          left=0.02, right=0.98, top=0.905, bottom=0.085)
    ax_w = fig.add_subplot(gs[0, :])
    ax_e = fig.add_subplot(gs[1, 0])
    ax_n = fig.add_subplot(gs[1, 1])

    europe = (-11, 28, 43.2, 63.5)
    nl = (3.55, 6.2, 51.2, 52.65)
    in_box = lambda r, b: b[0] <= r.lon <= b[1] and b[2] <= r.lat <= b[3]

    draw_panel(ax_w, polys, inst, home, (-100, 150, -40, 66),
               label_filter=lambda r: not in_box(r, europe), fontsize=8, bend=0.22, manual_labels=True)
    draw_panel(ax_e, polys, inst, home, europe, label_filter=lambda r: not in_box(r, nl),
               fontsize=7.5, bend=0.15, arcs_to_outside=False)
    draw_panel(ax_n, polys, inst, home, nl, label_filter=lambda r: True, fontsize=8.5, bend=0.12,
               lw_scale=1.4, manual_labels=True, arcs_to_outside=False)

    # zoom boxes
    for ax, b in ((ax_w, europe), (ax_e, nl)):
        ax.add_patch(plt.Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fill=False, ec=TEXT2,
                                   lw=0.9, ls=(0, (3, 2)), zorder=6))
    for ax, t in ((ax_w, "World"), (ax_e, "Europe"), (ax_n, "The Netherlands")):
        ax.text(0.012, 0.985, t, transform=ax.transAxes, va="top", ha="left", fontsize=11,
                fontweight="bold", color=TEXT, zorder=7)
    ax_n.annotate(f"Leiden University (home)\n{int(home.n_coauthors)} co-authors",
                  (home.lon, home.lat), xytext=(3.75, 52.45), fontsize=9, color=TEXT, fontweight="bold",
                  arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6), zorder=7)

    # header
    n_pubs = int((pubs.include & pubs.kind.ne("edited proceedings")).sum())
    n_countries = inst.country.nunique()
    fig.text(0.02, 0.965, f"Where {EGO}'s co-authors work", fontsize=18, fontweight="bold", color=TEXT)
    fig.text(0.02, 0.918,
             f"{len(people)} co-authors on {n_pubs} publications, at {len(inst)} institutions in {n_countries} countries.\n"
             "Curves run from Leiden; circle area and curve width scale with the number of joint publications. "
             "Labels give the number of co-authors where > 1.",
             fontsize=10, color=TEXT2)

    # legends
    sect = [Line2D([], [], marker="o", ls="", ms=9, mfc=c, mec="white", label=s.capitalize())
            for s, c in SECTOR_COLOR.items()]
    sect.append(Line2D([], [], marker="*", ls="", ms=13, mfc=EGO_COLOR, mec="white", label="Home institution"))
    leg1 = fig.legend(handles=sect, loc="lower left", bbox_to_anchor=(0.02, 0.03), ncol=4, frameon=False,
                      fontsize=9.5, title="Sector", title_fontsize=9.5, alignment="left")
    sizes = [1, 5, 10, 20]
    sz = [Line2D([], [], marker="o", ls="", ms=np.sqrt(size_of(n)), mfc="#c3c8cf", mec="white", label=str(n))
          for n in sizes]
    fig.legend(handles=sz, loc="lower left", bbox_to_anchor=(0.50, 0.03), ncol=4, frameon=False, fontsize=9.5,
               title="Joint publications", title_fontsize=9.5, alignment="left", columnspacing=1.6)
    n_unloc = int(people["lat"].isna().sum())
    fig.text(0.02, 0.008, f"Affiliations: Google Scholar profiles, curated (see data/coauthor_affiliations.csv). "
             f"{n_unloc} co-author(s) without a location not shown. Basemap: Natural Earth.",
             ha="left", va="bottom", fontsize=8, color=TEXT2)

    FIG.mkdir(exist_ok=True)
    for ext in ("png", "pdf", "svg"):
        fig.savefig(FIG / f"coauthor_map.{ext}", dpi=220, facecolor="white")
    print("wrote", FIG / "coauthor_map.png")


if __name__ == "__main__":
    main()
