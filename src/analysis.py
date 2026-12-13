"""Exercice 7 : analyse et interprétation des résultats (tableaux 9.1, 9.2 et visualisations).

Usage :
    python src/evaluation.py   # d'abord (produit results/eval_resultats.csv)
    python src/analysis.py     # tableaux + figures dans results/figures/

Figures produites :
    fig1_recall_chunking.png     Recall@5 par technique de chunking (pour chaque modèle)
    fig2_recall_embedding.png    Recall@5 par modèle d'embedding (chunking retenu fixé)
    fig3_qualite_temps.png       qualité (Recall@5) en fonction du temps d'exécution
    fig4_heatmap_recall.png      Recall@5 des 15 configurations x 3 modèles
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from chunking import CONFIGS, TECHNIQUES
from indexing import RETAINED

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
FIG_DIR = RESULTS_DIR / "figures"

MODELS = ["MiniLM", "Multilingual-E5", "BGE-M3"]
TECH_ORDER = list(TECHNIQUES.values())
# Couleur = identité du modèle, même ordre et même couleur dans toutes les figures
# (palette catégorielle validée : séparation daltonisme OK, légende + tableau fournis).
MODEL_COLORS = {"MiniLM": "#257de0", "Multilingual-E5": "#f47230", "BGE-M3": "#00b894"}
TECH_MARKERS = {"Character-based": "o", "Word-based": "s", "Sentence-based": "^",
                "Paragraph-based": "D"}
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
FIXED_MODEL = "MiniLM"          # 9.1 : embedding fixé (comme proposé par l'énoncé)
# Figure 3 : décalages manuels (en points) des étiquettes pour les points superposés
LABEL_OFFSETS = {
    "a": {"E04": (-22, 10), "E10": (18, -8), "E07": (12, 8), "E01": (12, -6),
          "E09": (-22, 10), "E06": (18, -10)},
    "b": {"E04": (16, 8), "E10": (-18, -6), "E07": (12, 10), "E01": (12, -6),
          "E06": (-20, -10), "E09": (8, 12)},
}


def style(ax, ylabel: str, ylim=(0, 1.0)) -> None:
    ax.set_ylabel(ylabel, color=TEXT2)
    ax.set_ylim(*ylim)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color("#bbbbbb")
    ax.tick_params(colors=TEXT2)


def load() -> pd.DataFrame:
    df = pd.read_csv(RESULTS_DIR / "eval_resultats.csv")
    df["exp"] = df["exp"].fillna("")
    return df


def retained(df: pd.DataFrame) -> pd.DataFrame:
    return df[df.config.isin(RETAINED.values())]


# =============================================================== tableaux
def table_9_1(df: pd.DataFrame, model: str = FIXED_MODEL) -> pd.DataFrame:
    t = retained(df)[lambda d: d.modele == model].set_index("chunking").loc[TECH_ORDER]
    return t[["config", "precision@5", "recall@5", "mrr", "nb_chunks"]].round(3)


def best_technique(df: pd.DataFrame) -> str:
    """Technique retenue pour 9.2 : meilleur Recall@5 moyen sur les 3 modèles (puis MRR)."""
    g = retained(df).groupby("chunking")[["recall@5", "mrr"]].mean()
    return g.sort_values(["recall@5", "mrr"], ascending=False).index[0]


def table_9_2(df: pd.DataFrame, technique: str) -> pd.DataFrame:
    t = retained(df)[lambda d: d.chunking == technique].set_index("modele").loc[MODELS]
    return t[["config", "precision@5", "recall@5", "mrr", "temps_requete_ms",
              "temps_embedding_s"]].round(3)


# =============================================================== figures
def bar_gap_kwargs() -> dict:
    return dict(edgecolor="white", linewidth=2)   # 2 px d'espace entre barres adjacentes


def fig1_recall_chunking(df: pd.DataFrame) -> Path:
    d = retained(df)
    x = np.arange(len(TECH_ORDER))
    w = 0.26
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for i, m in enumerate(MODELS):
        vals = [d[(d.chunking == t) & (d.modele == m)]["recall@5"].iloc[0] for t in TECH_ORDER]
        ax.bar(x + (i - 1) * w, vals, w, color=MODEL_COLORS[m], label=m, **bar_gap_kwargs())
    labels = [f"{t}\n({RETAINED[t[0]]})" for t in TECH_ORDER]
    ax.set_xticks(x, labels, color=TEXT)
    style(ax, "Recall@5")
    ax.set_title("Recall@5 selon la technique de chunking (K = 5, 20 questions)",
                 color=TEXT, loc="left", fontsize=11)
    ax.legend(frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(0, -0.16))
    fig.tight_layout()
    return save(fig, "fig1_recall_chunking.png")


def fig2_recall_embedding(df: pd.DataFrame, technique: str) -> Path:
    d = retained(df)[lambda d: d.chunking == technique].set_index("modele").loc[MODELS]
    fig, ax = plt.subplots(figsize=(6.5, 4.4))
    bars = ax.bar(MODELS, d["recall@5"], 0.55, color=[MODEL_COLORS[m] for m in MODELS],
                  **bar_gap_kwargs())
    # étiquettes directes : 3 barres seulement, la valeur est l'information principale
    ax.bar_label(bars, labels=[f"{v:.3f}" for v in d["recall@5"]], color=TEXT, fontsize=9,
                 padding=3)
    style(ax, "Recall@5", ylim=(0, 1.1))
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    ax.tick_params(axis="x", colors=TEXT)
    cfg = RETAINED[technique[0]]
    ax.set_title(f"Recall@5 selon le modèle d'embedding ({technique}, {cfg})",
                 color=TEXT, loc="left", fontsize=11, pad=12)
    fig.tight_layout()
    return save(fig, "fig2_recall_embedding.png")


def fig3_quality_time(df: pd.DataFrame) -> Path:
    """Deux panneaux, chacun avec un seul axe y (pas de double axe) :
    (a) temps moyen par question, (b) temps d'encodage du corpus."""
    d = retained(df).copy()
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    panels = [("temps_requete_ms", "Temps moyen par question (ms)", "a"),
              ("temps_embedding_s", "Temps d'encodage de tous les chunks (s)", "b")]
    for ax, (col, xlabel, letter) in zip(axes, panels):
        for _, r in d.iterrows():
            ax.scatter(r[col], r["recall@5"], s=90, marker=TECH_MARKERS[r.chunking],
                       color=MODEL_COLORS[r.modele], edgecolor="white", linewidth=1.5,
                       zorder=3)
        # Points très proches : étiquette décalée + trait de rappel vers SON point,
        # pour qu'aucune étiquette ne paraisse appartenir au point voisin.
        offsets = LABEL_OFFSETS.get(letter, {})
        for _, r in d.iterrows():
            dx, dy = offsets.get(r.exp, (7, 3))
            leader = r.exp in offsets
            ax.annotate(r.exp, (r[col], r["recall@5"]), xytext=(dx, dy),
                        ha="left" if dx >= 0 else "right", va="center",
                        textcoords="offset points", fontsize=7.5, color=TEXT2,
                        arrowprops=dict(arrowstyle="-", color="#aaaaaa", lw=0.7,
                                        shrinkA=0, shrinkB=5) if leader else None)
        style(ax, "Recall@5" if letter == "a" else "", ylim=(0.5, 1.02))
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_xlim(left=0)
        ax.set_xlabel(xlabel, color=TEXT2)
        ax.set_title(f"({letter}) Qualité vs {xlabel.split(' (')[0].lower()}",
                     color=TEXT, loc="left", fontsize=10.5)
    # légende double : couleur = modèle, forme = technique
    h_models = [plt.Line2D([], [], marker="o", ls="", color=MODEL_COLORS[m], markersize=9,
                           label=m) for m in MODELS]
    h_tech = [plt.Line2D([], [], marker=TECH_MARKERS[t], ls="", color="#888888",
                         markersize=8, label=t) for t in TECH_ORDER]
    fig.legend(handles=h_models + h_tech, frameon=False, ncol=7, loc="lower center",
               fontsize=8.5)
    fig.suptitle("Qualité de recherche et temps d'exécution (E01–E12)", color=TEXT,
                 x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    return save(fig, "fig3_qualite_temps.png")


def fig4_heatmap(df: pd.DataFrame, metric: str = "recall@5") -> Path:
    piv = df.pivot(index="config", columns="modele", values=metric).reindex(list(CONFIGS))[MODELS]
    fig, ax = plt.subplots(figsize=(6.2, 7.2))
    im = ax.imshow(piv.values, cmap="Blues", vmin=0.4, vmax=1.0, aspect="auto")
    for (i, j), v in np.ndenumerate(piv.values):
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8.5,
                color="white" if v > 0.78 else TEXT)
    ax.set_xticks(range(len(MODELS)), MODELS, color=TEXT)
    ax.set_yticks(range(len(piv)), [f"{c} ({TECHNIQUES[c[0]].split('-')[0]})" for c in piv.index],
                  color=TEXT, fontsize=8.5)
    ax.xaxis.tick_top()
    # séparateurs entre techniques
    for y in [3.5, 7.5, 11.5]:
        ax.axhline(y, color="white", lw=3)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.05, pad=0.03)
    cb.set_label("Recall@5", color=TEXT2)
    cb.outline.set_visible(False)
    ax.set_title("Recall@5 : 15 configurations de chunking × 3 modèles", color=TEXT,
                 fontsize=10.5, pad=28)
    fig.tight_layout()
    return save(fig, "fig4_heatmap_recall.png")


def save(fig, name: str) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / name
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


# =============================================================== main
def main() -> None:
    pd.set_option("display.width", 200)
    df = load()

    print(f"=== Tableau 9.1 : comparaison des techniques de chunking (embedding fixé : "
          f"{FIXED_MODEL}) ===")
    t91 = table_9_1(df)
    print(t91.to_string())
    for m in MODELS[1:]:
        print(f"\n  (complément) même tableau avec {m} :")
        print(table_9_1(df, m).to_string())

    tech = best_technique(df)
    print(f"\n=== Tableau 9.2 : comparaison des modèles d'embedding (chunking fixé : "
          f"{tech}, {RETAINED[tech[0]]}) ===")
    print("Technique retenue = meilleur Recall@5 moyen sur les 3 modèles :")
    print(retained(df).groupby("chunking")[["recall@5", "mrr"]].mean().round(3)
          .sort_values("recall@5", ascending=False).to_string())
    t92 = table_9_2(df, tech)
    print()
    print(t92.to_string())

    t91.to_csv(RESULTS_DIR / "tableau_9_1.csv", encoding="utf-8-sig")
    t92.to_csv(RESULTS_DIR / "tableau_9_2.csv", encoding="utf-8-sig")

    (RESULTS_DIR / "tableaux_resultats.md").write_text(markdown_tables(df), encoding="utf-8")
    print("\nTableaux Markdown : results/tableaux_resultats.md")

    paths = [fig1_recall_chunking(df), fig2_recall_embedding(df, tech),
             fig3_quality_time(df), fig4_heatmap(df)]
    print("\nFigures :")
    for p in paths:
        print("  " + str(p.relative_to(ROOT)))



# =============================================================== tableaux Markdown
def fmt(v, nd=3) -> str:
    return f"{v:.{nd}f}".replace(".", ",")


def markdown_tables(df: pd.DataFrame) -> str:
    """Tous les tableaux chiffrés du compte rendu, régénérés à partir des CSV
    (évite les chiffres recopiés à la main et périmés)."""
    out = ["<!-- Fichier généré par src/analysis.py : ne pas modifier à la main -->\n"]
    m = df[df.exp != ""].sort_values("exp")
    out.append("### Matrice E01–E12 (K = 5, 20 questions)\n")
    out.append("| Exp. | Chunking | Embedding | Precision@5 | Recall@5 | MRR | Hit@5 | Nb chunks |"
               " Embeddings (s) | Index (ms) | Requête (ms) |")
    out.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in m.itertuples():
        out.append(f"| {r.exp} | {r.chunking} ({r.config}) | {r.modele} | {fmt(r._5, 2)} | "
                   f"{fmt(r._6)} | {fmt(r.mrr)} | {fmt(r._8, 2)} | {r.nb_chunks} | "
                   f"{fmt(r.temps_embedding_s, 2)} | {fmt(r.temps_index_ms, 2)} | "
                   f"{fmt(r.temps_requete_ms, 1)} |")

    out.append("\n### Grille complète : 15 configurations × 3 modèles\n")
    out.append("| Config | R@5 MiniLM | R@5 E5 | R@5 BGE-M3 | MRR MiniLM | MRR E5 | MRR BGE-M3 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|")
    piv = {k: df.pivot(index="config", columns="modele", values=k) for k in ["recall@5", "mrr"]}
    for c in CONFIGS:
        p = ", ".join(f"{v}" for v in CONFIGS[c][1].values())
        out.append(f"| {c} ({p}) | " + " | ".join(fmt(piv[k].loc[c, mo])
                   for k in ["recall@5", "mrr"] for mo in MODELS) + " |")

    out.append("\n### Moyennes par modèle (15 configurations)\n")
    g = df.groupby("modele")[["precision@5", "recall@5", "mrr", "temps_requete_ms"]].mean().loc[MODELS]
    out.append("| Modèle | Precision@5 | Recall@5 | MRR | Requête (ms) |\n|---|---:|---:|---:|---:|")
    for mo, r in g.iterrows():
        out.append(f"| {mo} | {fmt(r['precision@5'])} | {fmt(r['recall@5'])} | {fmt(r.mrr)} | "
                   f"{fmt(r.temps_requete_ms, 1)} |")

    out.append("\n### Moyennes par technique (configurations retenues, 3 modèles)\n")
    g = retained(df).groupby("chunking")[["precision@5", "recall@5", "mrr"]].mean().loc[TECH_ORDER]
    out.append("| Technique | Precision@5 | Recall@5 | MRR |\n|---|---:|---:|---:|")
    for t, r in g.iterrows():
        out.append(f"| {t} | {fmt(r['precision@5'])} | {fmt(r['recall@5'])} | {fmt(r.mrr)} |")

    per_q = pd.read_csv(RESULTS_DIR / "eval_par_question.csv")
    per_q = per_q[per_q.exp.notna()]
    out.append("\n### Recall@5 par catégorie de questions (E01–E12)\n")
    cats = ["definition", "mecanisme", "information_precise", "multi_documents"]
    pc = per_q.pivot_table(index="exp", columns="categorie", values="recall", aggfunc="mean")[cats]
    out.append("| Exp. | Définition | Mécanisme | Info. précise | Multi-documents |\n|---|---:|---:|---:|---:|")
    for e, r in pc.iterrows():
        out.append(f"| {e} | " + " | ".join(fmt(r[c], 2) for c in cats) + " |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
