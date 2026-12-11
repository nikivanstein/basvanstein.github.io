"""Step 2b - co-author graph with annotated research themes.

Reads  data/coauthors.csv, data/coauthor_edges.csv, data/publications_clean.csv
Writes figures/coauthor_network.{png,pdf,svg}  and  data/network_layout.csv (node positions, for re-use)

Nodes   = co-authors (the ego is left out: she is connected to everyone).
Edges   = two co-authors appeared together on one of the ego's papers; width ~ #shared papers.
Colour  = co-author's dominant research theme (title-based classification, see common.THEMES).
Layout  = force-directed, with an invisible 'theme hub' per theme pulling members together, so the
          picture shows both who works together and around which theme.
Run:  python scripts/plot_network.py  [--min-label 4] [--seed 7]
"""
from __future__ import annotations

import argparse
import zlib

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from adjustText import adjust_text
from matplotlib.lines import Line2D
from scipy.spatial import ConvexHull

from common import DATA, EGO, FIG, GRID, TEXT, TEXT2, THEME_COLOR, THEME_KEYS, THEME_LABEL

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "svg.fonttype": "none", "pdf.fonttype": 42})


THEME_WRAPPED = {
    "llm_aad": "LLM-driven\nalgorithm design",
    "xai": "Explainable AI\n& interpretability",
    "bench": "Benchmarking, landscapes\n& structural bias",
    "surrogate": "Surrogate-assisted &\nBayesian optimization",
    "eng": "Engineering design &\n3D shape optimization",
    "industry": "Industrial ML, anomaly\ndetection & PHM",
    "llm": "LLMs, agents\n& reasoning",
    "dl": "Deep, continual &\nfederated learning",
}


def node_size(n):
    return 28 + 55 * np.sqrt(np.asarray(n, float))


def theme_layout(G, people, seed=7, hub_weight=3.0, detached_boost=4.0):
    """Spring layout with fixed theme hubs on a circle; returns positions of the real nodes."""
    H = G.copy()
    # the most frequent co-authors touch nearly everyone; damp their pull so the theme clusters can spread out
    top = people.nlargest(2, "n_joint_papers")["name"].tolist()
    for a, b, d in H.edges(data=True):
        if a in top or b in top:
            d["weight"] *= 0.3
    angles = np.linspace(0, 2 * np.pi, len(THEME_KEYS), endpoint=False) + np.pi / 2
    hub_pos = {f"__{t}": np.array([np.cos(a), np.sin(a)]) * 1.0 for t, a in zip(THEME_KEYS, angles)}
    tcols = [f"theme_{t}" for t in THEME_KEYS]
    giant = max(nx.connected_components(G), key=len)
    for _, r in people.iterrows():
        tot = r[tcols].sum()
        boost = 1.0 if r["name"] in giant else detached_boost
        for t in THEME_KEYS:
            share = r[f"theme_{t}"] / tot if tot else 0
            if share > 0:
                H.add_edge(r["name"], f"__{t}", weight=hub_weight * boost * share)
    init = {n: hub_pos.get(n, np.random.default_rng(zlib.crc32(n.encode())).normal(0, 0.3, 2)) for n in H}
    pos = nx.spring_layout(H, pos=init, fixed=list(hub_pos), weight="weight", k=0.2, iterations=800, seed=seed)
    return {n: p for n, p in pos.items() if not n.startswith("__")}, hub_pos


def main(min_label=4, seed=7):
    people = pd.read_csv(DATA / "coauthors.csv")
    edges = pd.read_csv(DATA / "coauthor_edges.csv")
    pubs = pd.read_csv(DATA / "publications_clean.csv")
    people = people[people.primary_theme.notna()].copy()

    G = nx.Graph()
    G.add_nodes_from(people.name)
    for _, e in edges.iterrows():
        if e.source in G and e.target in G:
            G.add_edge(e.source, e.target, weight=float(e.weight))
    # log-damp very heavy edges so the hub (most-frequent co-author) doesn't collapse the layout
    for _, _, d in G.edges(data=True):
        d["weight"] = 1 + np.log(d["weight"])

    pos, hub_pos = theme_layout(G, people, seed=seed)
    pd.DataFrame([(n, *p) for n, p in pos.items()], columns=["name", "x", "y"]).to_csv(
        DATA / "network_layout.csv", index=False)

    P = people.set_index("name")
    fig, ax = plt.subplots(figsize=(16, 13), facecolor="white")
    fig.subplots_adjust(left=0.005, right=0.775, top=0.90, bottom=0.02)
    ax.set_axis_off()

    # theme regions: soft convex hull around the core of each theme (main component only, outliers trimmed)
    giant = max(nx.connected_components(G), key=len)
    for t in THEME_KEYS:
        pts = np.array([pos[n] for n in P.index[P.primary_theme == t] if n in giant])
        if len(pts) < 3:
            continue
        c = np.median(pts, axis=0)
        d = np.linalg.norm(pts - c, axis=1)
        core = pts[d <= np.quantile(d, 0.7)] if len(pts) > 6 else pts
        if len(core) < 3:
            continue
        hull = core[ConvexHull(core).vertices]
        hc = hull.mean(axis=0)
        hull = hc + (hull - hc) * 1.12 + 0.025 * (hull - hc) / np.linalg.norm(hull - hc, axis=1, keepdims=True)
        ax.fill(*hull.T, color=THEME_COLOR[t], alpha=0.07, lw=0, zorder=0)
        ax.plot(*np.vstack([hull, hull[:1]]).T, color=THEME_COLOR[t], alpha=0.35, lw=1.0, ls=(0, (4, 3)), zorder=0)

    # edges
    E = sorted(G.edges(data=True), key=lambda e: e[2]["weight"])
    for a, b, d in E:
        w = d["weight"]
        same = P.at[a, "primary_theme"] == P.at[b, "primary_theme"]
        col = THEME_COLOR[P.at[a, "primary_theme"]] if same else "#9aa1a9"
        ax.plot(*np.array([pos[a], pos[b]]).T, color=col, lw=0.35 + 0.9 * (w - 1),
                alpha=0.22 + 0.12 * min(w - 1, 3), zorder=1, solid_capstyle="round")

    # nodes
    order = P.sort_values("n_joint_papers").index
    xy = np.array([pos[n] for n in order])
    ax.scatter(xy[:, 0], xy[:, 1], s=node_size(P.loc[order, "n_joint_papers"]),
               c=[THEME_COLOR[t] for t in P.loc[order, "primary_theme"]],
               edgecolor="white", linewidth=1.1, zorder=3)

    # theme labels: on a ring at each theme hub's angle (hubs are evenly spaced, so labels never collide)
    allxy = np.array(list(pos.values()))
    centre = allxy.mean(axis=0)
    radius = np.max(np.linalg.norm(allxy - centre, axis=1)) + 0.10
    paper_themes = pubs.loc[pubs.include & pubs.kind.ne("edited proceedings"), "themes"].fillna("").str.split(";")
    for t in THEME_KEYS:
        v = hub_pos[f"__{t}"]
        u = v / np.linalg.norm(v)
        lp = centre + u * radius
        ha = "left" if u[0] < -0.3 else "right" if u[0] > 0.3 else "center"
        if ha != "center":      # side labels hug the canvas edge, leaving the middle to the graph
            lp = np.array([centre[0] + np.sign(u[0]) * (radius + 0.83), lp[1]])
        n_papers = int(paper_themes.map(lambda ts: t in ts).sum())
        ax.text(*lp, f"{THEME_WRAPPED[t]}\n{(P.primary_theme == t).sum()} co-authors · {n_papers} papers",
                ha=ha, va="center", fontsize=10, fontweight="bold", color=TEXT, zorder=6, linespacing=1.25,
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=THEME_COLOR[t], lw=1.6, alpha=0.95))
    ax.set_xlim(centre[0] - radius - 0.85, centre[0] + radius + 0.85)
    ax.set_ylim(centre[1] - radius - 0.16, centre[1] + radius + 0.16)
    ax.set_aspect("equal")

    # person labels
    # person labels (bigger for frequent co-authors), all placed together by adjustText
    halo = [pe.withStroke(linewidth=2.6, foreground="white")]
    hubs = P.sort_values("n_joint_papers", ascending=False).index[:2]
    hub_texts = []
    for n, (dx, dy, ha) in zip(hubs, ((0, -28, "center"), (-26, 20, "right"))):
        hub_texts.append(ax.annotate(n, pos[n], xytext=(dx, dy), textcoords="offset points", ha=ha, va="center",
                                     fontsize=12.5, fontweight="bold", color=TEXT, zorder=7, path_effects=halo,
                                     arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.5, shrinkA=0, shrinkB=6)))
    lab = P[(P.n_joint_papers >= min_label) & ~P.index.isin(hubs)]
    texts = [ax.text(*pos[n], n, fontsize=min(12.5, 7.6 + 1.1 * np.log1p(r.n_joint_papers / 3)), color=TEXT, zorder=5,
                     fontweight="bold" if r.n_joint_papers >= 10 else "normal", path_effects=halo)
             for n, r in lab.iterrows()]
    np.random.seed(seed)      # adjustText uses numpy's global RNG
    fig.canvas.draw()
    adjust_text(texts, ax=ax, x=list(xy[:, 0]), y=list(xy[:, 1]), objects=hub_texts, force_text=(0.25, 0.4),
                force_static=(0.25, 0.4), force_pull=(0.08, 0.08), expand=(1.08, 1.25), max_move=(45, 45),
                iter_lim=1500, min_arrow_len=6, arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.4))

    # header + legends
    n_pubs = int((pubs.include & pubs.kind.ne("edited proceedings")).sum())
    fig.text(0.015, 0.965, f"{EGO}'s co-author network by research theme", fontsize=18, fontweight="bold",
             color=TEXT)
    fig.text(0.015, 0.925,
             f"{len(P)} co-authors on {n_pubs} publications ({int(pubs.year.min())}–{int(pubs.year.max())}). "
             f"{EGO} is omitted, as she is connected to every node.\n"
             "Two co-authors are linked when they share a paper; colour shows each co-author's dominant theme; "
             f"names shown for ≥ {min_label} joint papers.",
             fontsize=10, color=TEXT2)

    th = [Line2D([], [], marker="o", ls="", ms=10, mfc=THEME_COLOR[t], mec="white", label=THEME_LABEL[t])
          for t in THEME_KEYS]
    leg = fig.legend(handles=th, loc="upper left", bbox_to_anchor=(0.785, 0.86), frameon=False, fontsize=9,
                     title="Dominant theme", title_fontsize=10, alignment="left", labelspacing=0.9)
    sizes = [1, 5, 20, 100]
    sz = [Line2D([], [], marker="o", ls="", ms=np.sqrt(node_size(n)), mfc="#c3c8cf", mec="white", label=str(n))
          for n in sizes]
    fig.legend(handles=sz, loc="upper left", bbox_to_anchor=(0.785, 0.52), frameon=False, fontsize=9,
               title="Joint publications with ego", title_fontsize=10, alignment="left", labelspacing=1.6,
               borderpad=0.8)
    ed = [Line2D([], [], color="#9aa1a9", lw=0.35, label="1 shared paper"),
          Line2D([], [], color="#9aa1a9", lw=0.35 + 0.9 * np.log(5), label="5 shared papers"),
          Line2D([], [], color=THEME_COLOR["xai"], lw=1.2, alpha=0.6, label="within one theme (coloured)")]
    fig.legend(handles=ed, loc="upper left", bbox_to_anchor=(0.785, 0.24), frameon=False, fontsize=9,
               title="Links", title_fontsize=10, alignment="left")
    fig.text(0.79, 0.04, "Themes: keyword classification of titles\n(scripts/common.py → THEMES).",
             fontsize=8, color=TEXT2)

    FIG.mkdir(exist_ok=True)
    for ext in ("png", "pdf", "svg"):
        fig.savefig(FIG / f"coauthor_network.{ext}", dpi=220, facecolor="white")
    print("wrote", FIG / "coauthor_network.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-label", type=int, default=4)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    main(a.min_label, a.seed)
