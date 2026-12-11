"""Shared helpers: paths, name normalisation, theme definitions, palette."""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
FIG = ROOT / "figures"
CACHE = ROOT / "cache"

EGO = "Niki van Stein"
EGO_INSTITUTION = "leiden"

# ---------------------------------------------------------------- names
PARTICLES = {"van", "de", "der", "den", "da", "von", "di", "del", "le", "la"}


def ascii_fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def split_scholar_name(raw: str) -> tuple[str, str]:
    """'De Winter, Roy' -> ('De Winter', 'Roy'); 'Winter, R de' -> ('de Winter', 'R');
    'V. Kononova, Anna' -> ('Kononova', 'Anna')."""
    raw = raw.strip().strip(";").strip()
    if "," in raw:
        last, given = [p.strip() for p in raw.split(",", 1)]
    else:
        parts = raw.split()
        last, given = parts[-1], " ".join(parts[:-1])
    # trailing particles in the given-name part belong to the surname
    g = given.split()
    moved = []
    while g and g[-1].lower() in PARTICLES:
        moved.insert(0, g.pop())
    if moved:
        last = " ".join(moved + [last])
    # leading initials glued to the surname ('V. Kononova')
    last = re.sub(r"^(?:[A-Z]\.\s*)+", "", last).strip()
    return last, " ".join(g)


def surname_core(last: str) -> str:
    toks = [t for t in ascii_fold(last).replace("-", " ").split() if t not in PARTICLES]
    return " ".join(toks)


def is_initials(given: str) -> bool:
    """'THW', 'T. H. W.', 'AV', 'B', 'DL' -> True; 'Thomas HW', 'Fu Xing' -> False."""
    first = given.replace(".", " ").split()
    if not first:
        return True
    tok = first[0]
    return len(tok) == 1 or (tok.isupper() and len(tok) <= 3)


def is_ego(last: str, given: str) -> bool:
    return surname_core(last) == "stein" and (given[:1].upper() in {"B", "N"} or given == "")


# ---------------------------------------------------------------- themes
# Ordered: earlier themes win ties when picking a paper's / author's primary theme.
THEMES = [
    ("llm_aad", "LLM-driven algorithm design",
     r"llamea|blade|llm[- ]driven|large language model evolution|automated algorithm design|"
     r"metaheuristic design|code evolution|design of heuristics|llm.*(algorithm|heuristic|evolution|benchmark design)|"
     r"evolutionary computation and large language|large language models and evolutionary|"
     r"automated design of algorithm|algorithm discovery|evohiit|evomo-sr|prompting strategies|auto-tuning optimizers|"
     r"executable pipeline programs|feature engineering|evolution of algorithms"),
    ("xai", "Explainable AI & interpretability",
     r"explainab|xai|counterfactual|interpretab|sensitivity analysis|global sensitivity|"
     r"opaque nature|feature importance|semantic continuity|fairness|racial|explanation"),
    ("bench", "Benchmarking, landscapes & structural bias",
     r"structural bias|benchmark|bbob|(?<!loss )landscape|ela-guided|attractor|stalling|meta-features|"
     r"features used for representing|raven roost|ill-conditional|parameter optimization.thirty|"
     r"differential evolution|cma-es|reproducibility|symbolic regression|block-bench|algorithm configuration data"),
    ("surrogate", "Surrogate-assisted & Bayesian optimization",
     r"kriging|bayesian|efficient global optimization|surrogate|acquisition|samo-cobra|expensive|"
     r"multi-objective optimization|constrained multi-objective|ensembles for efficient|meta-models|"
     r"hyper-parameter|automatic configuration|neural architecture|neural network design|nsga|job shop|vehicle routing|maxsat"),
    ("eng", "Engineering design & 3D shape optimization",
     r"ship|point cloud|shape (optim|repr|edit)|3d|vehicle dynamics|crash|optical|lens|photonic|cooke|spectrometer|"
     r"topology optimization|evocad|car designs|meshes|symmetr"),
    ("industry", "Industrial ML, anomaly detection & PHM",
     r"anomaly|manufactur|industrial|process control|remaining useful life|maintenance|engine|"
     r"missing value|outlier|bus line|spirometry|time series|optimizing analytics|channel selection|subgroup"),
    ("llm", "LLMs, agents & reasoning",
     r"reasoning|agentic|chain of thought|chain-of-thought|hallucination|retrieval-augmented|music|"
     r"legal document|token attribution|language grounding|economic simulation"),
    ("dl", "Deep, continual & federated learning",
     r"continual|federated|pruning|diffusion|flow matching|tabular|domain-incremental|generative|autoencoder|"
     r"regression|clustering|deep learning"),
]
THEME_KEYS = [t[0] for t in THEMES]
THEME_LABEL = {k: lab for k, lab, _ in THEMES}
THEME_RE = {k: re.compile(rx, re.I) for k, _, rx in THEMES}

# Validated 8-slot categorical palette (light mode), fixed order = THEMES order.
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
THEME_COLOR = dict(zip(THEME_KEYS, PALETTE))

SECTOR_COLOR = {"academia": "#257de0", "research institute": "#00b894", "industry": "#f47230"}

TEXT = "#1f2328"
TEXT2 = "#5b6169"
GRID = "#d0d4d9"


def classify_title(title: str, venue: str = "") -> list[str]:
    """Multi-label theme assignment from title (venue as weak fallback)."""
    hits = [k for k in THEME_KEYS if THEME_RE[k].search(title)]
    if not hits and venue:
        hits = [k for k in THEME_KEYS if THEME_RE[k].search(venue)]
    return hits
