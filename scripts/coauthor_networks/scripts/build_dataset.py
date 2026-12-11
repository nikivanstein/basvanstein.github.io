"""Step 1 - build the clean co-authorship dataset.

Inputs  (data/raw/):   scholar_publications.csv   Google Scholar export
                        scholar_coauthors.txt      Scholar 'co-authors' panel (copy-paste)
Curated (data/):        institutions.csv            one row per lab / company, with coordinates
                        coauthor_affiliations.csv   person -> institution (+ source / confidence)
                        curation.yaml-like rules live in CURATION below (exclusions, fixes, aliases)
Outputs (data/):        publications_clean.csv      one row per paper, themes, include flag
                        authorships.csv             paper x author (long format)
                        coauthors.csv               one row per co-author: counts, years, themes, affiliation, coords
                        coauthor_edges.csv          co-author <-> co-author (shared papers with the ego)
                        institutions_summary.csv    one row per institution: #people, #papers, coords
                        unmatched_coauthors.txt     people still lacking an affiliation (edit coauthor_affiliations.csv)

Run:  python scripts/build_dataset.py
"""
from __future__ import annotations

import itertools
import re
from collections import Counter, defaultdict

import pandas as pd

from common import (PARTICLES, DATA, EGO, EGO_INSTITUTION, RAW, THEME_KEYS, THEME_LABEL, ascii_fold,
                    classify_title, is_ego, is_initials, split_scholar_name, surname_core)

# ------------------------------------------------------------------ curation rules
CURATION = {
    # (title substring, case-insensitive) -> reason ; rows are dropped entirely
    "drop": {
        "Domain-Incremental Learning-Appendix": "duplicate (appendix of ICCV paper)",
        "^Swarm and Evolutionary Computation$": "broken duplicate record of 'Parallel multi-objective optimization...'",
        r"^an\.\(2025\)$": "broken duplicate of 'Mechanistic interpretability for transformer-based TSC'",
        r"^\\title": "duplicate of 'Detecting and Repairing Hallucinations in RAG'",
        "^LLaMEA$": "broken duplicate of 'LLaMEA-SAGE'",
        "Diffusion models for tabular data: Challenges": "earlier version of arXiv:2502.17119 (kept newer title)",
        "Remaining useful life in complex multi-component systems: taxonomy": "earlier version of RUL taxonomy paper",
        "Adaptive model pruning in federated learning through loss exploration": "workshop duplicate of NeurIPS-W pruning paper",
        "Human-Competitive Results Awards": "event overview, not co-authored",
        "Modified Preference-Based Hypervolume": "not authored by ego (Scholar mis-attribution)",
        "Efficient constraint multi-objective optimization with applications in ship design": "PhD thesis supervised (single author)",
        "Prompting Strategies for Mutation and Crossover": "MSc thesis supervised (single author)",
    },
    # edited proceedings: kept in the table, but excluded from the network by default
    "editorial": ["Computational Intelligence: 1"],
    # spurious authors that Scholar merged in from the proceedings editors
    "drop_authors": {
        "TeVAE": ["Wagner, C", "Garibaldi, JM", "Marcelloni, F", "Lam, HK"],
        "Impact of Spatial Transformations": ["Macelloni, F", "Madani, K", "Filipe, J"],
    },
    # field fixes
    "fix": {
        "TX-Gen": {"Year": 2025, "Publication": "Proceedings of EXPLAINS 2025"},
    },
}

# (surname_core, first-given-token) -> canonical key ; for variants the generic matcher misses
KEY_ALIASES = {
    ("belbachir", "nabil"): ("belbachir", "ahmed"),
    ("tukker", "teuss"): ("tukker", "teus"),
    ("ferreira correia", "l"): ("correia", "lucas"),
    ("mohammadi amiri", "mohammad"): ("amiri", "mohammad"),
    ("cheng", "wong"): ("wong", "jian"),          # Scholar panel lists 'Wong Jian Cheng'
}
# canonical display names (otherwise taken from the Scholar panel, else the longest variant)
DISPLAY = {
    ("back", "thomas"): "Thomas Bäck",
    ("emmerich", "michael"): "Michael T.M. Emmerich",
    ("santiago rojo jr", "juan"): "Juan de Santiago Rojo Jr.",
    ("olhofer", ""): "Markus Olhofer",
    ("mezzi", "e"): "Emanuele Mezzi",
    ("renau", "quentin"): "Quentin Renau",
    ("raza", "ali"): "Ali Raza",
    ("wong", "jian"): "Jian Cheng Wong",
    ("amiri", "mohammad"): "Mohammad Mohammadi Amiri",
    ("correia", "lucas"): "Lucas Correia",
    ("belbachir", "ahmed"): "Ahmed Nabil Belbachir",
    ("kononova", "anna"): "Anna V. Kononova",
    ("tukker", "teus"): "Teus Tukker",
    ("thomson", "sarah"): "Sarah L. Thomson",
    ("rijn", "jan"): "Jan N. van Rijn",
    ("pan", "shuaiqun"): "Shuaiqun Pan",
    ("ham", "roeland"): "Roeland C.H.J. van Ham",
    ("heiningen", "pepijn"): "Pepijn van Heiningen",
    ("herik", "dirk"): "Dirk van den Herik",
    ("brownlee", "alexander"): "Alexander E.I. Brownlee",
    ("moerland", "thomas"): "Thomas M. Moerland",
}
SURNAME_FOLD = {"baeck": "back"}


def first_token(given: str) -> str:
    """First given name, or just its initial when only initials are known ('THW' -> 't')."""
    if is_initials(given):
        g = given.replace(".", " ").strip()
        return ascii_fold(g[:1]) if g else ""
    g = ascii_fold(given).replace(".", " ").split()
    return g[0].split("-")[0] if g else ""


def key_of(last: str, given: str) -> tuple[str, str]:
    sc = surname_core(last)
    sc = SURNAME_FOLD.get(sc, sc)
    k = (sc, first_token(given))
    return KEY_ALIASES.get(k, k)


# ------------------------------------------------------------------ Scholar co-author panel
def parse_scholar_panel(path) -> dict:
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    entries = []
    # first entry has no duplicated name line
    entries.append((lines[0], lines[1], lines[2] if lines[2].startswith("Verified") else ""))
    i = 3
    while i < len(lines) - 1:
        if lines[i] == lines[i + 1]:
            name = lines[i]
            aff = lines[i + 2] if i + 2 < len(lines) and not lines[i + 2].startswith("Verified") else ""
            j = i + 3 if aff else i + 2
            email = lines[j] if j < len(lines) and lines[j].startswith("Verified") else ""
            entries.append((name, aff, email))
            i = j + 1 if email else j
        else:
            i += 1
    out = {}
    for name, aff, email in entries:
        clean = re.sub(r"\(.*?\)", "", name).split(",")[0]
        clean = re.sub(r"^(Dr\.?|Prof\.?)\s+", "", clean)
        clean = re.sub(r"\s+", " ", clean).strip()
        parts = clean.split()
        if len(parts) > 1:
            i_last = len(parts) - 1
            while i_last > 1 and parts[i_last - 1].lower() in PARTICLES:
                i_last -= 1
            given, last = parts[0], " ".join(parts[i_last:])
        else:
            given, last = "", parts[0]
        k = key_of(last, given)
        if k in out:          # two different 'Kaifeng Yang's: keep the first (the EC one)
            continue
        out[k] = {"scholar_name": clean, "scholar_affiliation": aff,
                  "scholar_email_domain": email.replace("Verified email at ", "")}
    return out


# ------------------------------------------------------------------ main
def main():
    pubs = pd.read_csv(RAW / "scholar_publications.csv", dtype=str).fillna("")
    pubs = pubs[pubs["Title"].str.strip() != ""].reset_index(drop=True)
    pubs.insert(0, "pub_id", [f"P{i+1:03d}" for i in range(len(pubs))])

    # --- exclusions
    pubs["include"] = True
    pubs["note"] = ""
    for pat, why in CURATION["drop"].items():
        m = pubs["Title"].str.contains(pat, case=False, regex=True)
        pubs.loc[m, ["include", "note"]] = [False, why]
    pubs["kind"] = "paper"
    for pat in CURATION["editorial"]:
        m = pubs["Title"].str.contains(pat, regex=False)
        pubs.loc[m, "kind"] = "edited proceedings"
    pubs.loc[pubs["Publication"].eq("") & pubs["Publisher"].str.contains("Leiden|LIACS"), "kind"] = "thesis/report"
    for pat, fix in CURATION["fix"].items():
        m = pubs["Title"].str.contains(pat, regex=False)
        for col, v in fix.items():
            pubs.loc[m, col] = str(v)
    # exact-title duplicates (keep first = most complete record in Scholar order)
    norm = pubs["Title"].map(lambda t: re.sub(r"[^a-z0-9]", "", ascii_fold(t)))
    dup = norm.duplicated(keep="first") & pubs["include"]
    pubs.loc[dup, ["include", "note"]] = [False, "duplicate title"]

    pubs["year"] = pd.to_numeric(pubs["Year"], errors="coerce").astype("Int64")
    pubs["themes"] = [";".join(classify_title(t, v)) for t, v in zip(pubs["Title"], pubs["Publication"])]
    pubs["primary_theme"] = pubs["themes"].map(lambda s: s.split(";")[0] if s else "")

    # --- authorships
    panel = parse_scholar_panel(RAW / "scholar_coauthors.txt")
    rows, variants = [], defaultdict(Counter)
    for _, p in pubs.iterrows():
        drop = []
        for pat, names in CURATION["drop_authors"].items():
            if pat in p["Title"]:
                drop = names
        authors = [a.strip() for a in p["Authors"].split(";") if a.strip() and a.strip() not in drop]
        ego_seen = False
        for pos, a in enumerate(authors, 1):
            last, given = split_scholar_name(a)
            if is_ego(last, given):
                ego_seen = True
                rows.append((p.pub_id, pos, a, "EGO"))
                continue
            k = key_of(last, given)
            variants[k][f"{given} {last}".strip()] += 1
            rows.append((p.pub_id, pos, a, k))
        pubs.loc[pubs.pub_id == p.pub_id, "n_authors"] = len(authors)
        pubs.loc[pubs.pub_id == p.pub_id, "ego_listed"] = ego_seen

    # merge initial-only keys into the unique full-name key with the same surname + initial
    full_keys = {k for k in variants if len(k[1]) > 1}
    remap = {}
    for k in variants:
        if k in full_keys:
            continue
        cands = [f for f in full_keys if f[0] == k[0] and f[1][:1] == k[1][:1]]
        if not cands:
            cands = [f for f in panel if f[0] == k[0] and f[1][:1] == k[1][:1]]
        if len(cands) == 1:
            remap[k] = cands[0]
    auth = pd.DataFrame(rows, columns=["pub_id", "position", "raw_name", "key"])
    auth["key"] = auth["key"].map(lambda k: remap.get(k, k) if k != "EGO" else k)

    def display(k):
        if k == "EGO":
            return EGO
        if k in DISPLAY:
            return DISPLAY[k]
        if k in panel:
            return panel[k]["scholar_name"]
        vs = Counter()
        for kk, vv in variants.items():
            if remap.get(kk, kk) == k:
                vs.update(vv)
        # prefer longest given name, then non-ascii (diacritics), then frequency
        return max(vs, key=lambda v: (len(v.split()[0]) if v.split() else 0, v != ascii_fold(v), vs[v]))

    auth["name"] = auth["key"].map(display)
    auth = auth.merge(pubs[["pub_id", "include", "kind", "year", "themes"]], on="pub_id")
    auth["in_network"] = auth["include"] & auth["kind"].ne("edited proceedings")

    pubs.drop(columns=["Year"]).to_csv(DATA / "publications_clean.csv", index=False)
    auth.drop(columns=["key"]).to_csv(DATA / "authorships.csv", index=False)

    # --- co-author table
    net = auth[auth["in_network"]]
    ego_pubs = set(net.loc[net["name"] == EGO, "pub_id"]) | set(
        pubs.loc[pubs["include"] & ~pubs["ego_listed"].astype(bool), "pub_id"])  # truncated author lists
    co = net[(net["name"] != EGO) & net["pub_id"].isin(ego_pubs)]
    people = []
    for (name, key), g in co.groupby(["name", co["key"].astype(str)]):
        tc = Counter(t for ts in g["themes"] for t in ts.split(";") if t)
        prim = max(THEME_KEYS, key=lambda t: (tc[t], -THEME_KEYS.index(t))) if tc else ""
        k = eval(key) if key.startswith("(") else key
        pan = panel.get(k, {})
        people.append({
            "name": name,
            "n_joint_papers": g["pub_id"].nunique(),
            "first_year": g["year"].min(), "last_year": g["year"].max(),
            "primary_theme": prim, "primary_theme_label": THEME_LABEL.get(prim, ""),
            **{f"theme_{t}": tc[t] for t in THEME_KEYS},
            "name_variants": " | ".join(sorted(set(g["raw_name"]))),
            "scholar_affiliation": pan.get("scholar_affiliation", ""),
            "scholar_email_domain": pan.get("scholar_email_domain", ""),
        })
    people = pd.DataFrame(people).sort_values(["n_joint_papers", "name"], ascending=[False, True])

    # --- affiliations (curated) + institutions
    aff_path, inst_path = DATA / "coauthor_affiliations.csv", DATA / "institutions.csv"
    if aff_path.exists() and inst_path.exists():
        aff = pd.read_csv(aff_path).fillna("")
        inst = pd.read_csv(inst_path).fillna("")
        people = people.merge(aff, on="name", how="left").merge(
            inst.rename(columns={"name": "institution_name"}), left_on="institution", right_on="key", how="left"
        ).drop(columns=["key"])
        missing = people.loc[people["institution"].fillna("").eq(""), "name"].tolist()
        bad = sorted(set(aff["institution"]) - set(inst["key"]) - {""})
        (DATA / "unmatched_coauthors.txt").write_text(
            "People without an affiliation row:\n" + "\n".join(missing) +
            "\n\nInstitution keys not in institutions.csv:\n" + "\n".join(bad) + "\n", encoding="utf-8")
        print(f"affiliations: {len(people) - len(missing)}/{len(people)} matched; unknown inst keys: {bad}")

        # institutions summary
        isum = people.dropna(subset=["lat"]).groupby("institution").agg(
            n_coauthors=("name", "size"), n_joint_authorships=("n_joint_papers", "sum"),
            coauthors=("name", lambda s: "; ".join(s))).reset_index()
        # distinct joint papers per institution
        name2inst = dict(zip(people["name"], people["institution"]))
        co2 = co.assign(institution=co["name"].map(name2inst))
        isum = isum.merge(co2.groupby("institution")["pub_id"].nunique().rename("n_joint_papers").reset_index(),
                          on="institution")
        isum = inst.merge(isum, left_on="key", right_on="institution").drop(columns=["institution"])
        isum.sort_values("n_joint_papers", ascending=False).to_csv(DATA / "institutions_summary.csv", index=False)
    people.to_csv(DATA / "coauthors.csv", index=False)

    # --- co-author <-> co-author edges (papers shared with the ego)
    pairs = Counter()
    pair_pubs = defaultdict(list)
    for pid, g in co.groupby("pub_id"):
        for a, b in itertools.combinations(sorted(set(g["name"])), 2):
            pairs[(a, b)] += 1
            pair_pubs[(a, b)].append(pid)
    edges = pd.DataFrame([(a, b, w, ";".join(pair_pubs[(a, b)])) for (a, b), w in pairs.items()],
                         columns=["source", "target", "weight", "pub_ids"])
    edges.sort_values("weight", ascending=False).to_csv(DATA / "coauthor_edges.csv", index=False)

    print(f"publications: {len(pubs)} raw, {pubs['include'].sum()} kept, "
          f"{(pubs['include'] & pubs['kind'].ne('edited proceedings')).sum()} in network")
    print(f"co-authors: {len(people)}, co-author edges: {len(edges)}")
    print("theme counts (papers, primary):", pubs.loc[pubs.include, "primary_theme"].value_counts().to_dict())


if __name__ == "__main__":
    main()
