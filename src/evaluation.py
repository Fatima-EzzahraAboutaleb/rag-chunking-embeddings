"""Exercice 6 : évaluation de la qualité du Retrieval (Precision@K, Recall@K, MRR, temps).

Usage :
    python src/evaluation.py          # évalue les 15 configurations x 3 modèles sur les 20 questions

Sorties :
    results/eval_resultats.csv        une ligne par (configuration, modèle) : métriques + temps
    results/eval_par_question.csv     une ligne par (configuration, modèle, question)

Pertinence (voir results/protocole.md) :
    Les références sont des zones [start, end) du document source. Pour une configuration donnée,
    un chunk est pertinent pour une référence s'il couvre au moins 50 % des caractères d'une de
    ses variantes. Les identifiants de passages pertinents sont donc RECALCULÉS pour chaque
    découpage à partir des zones : ils ne dépendent jamais des indices d'une seule configuration.
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np

from chunking import CONFIGS, TECHNIQUES, Chunk, build_documents, load_chunks
from embeddings import MODEL_LABELS, MODELS, get_chunk_embeddings, unload_all
from indexing import EXPERIMENTS, K, build_store, search
from questions import Question, load_questions

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
MIN_COVERAGE = 0.5
N_REPEAT = 5          # répétitions par question pour la mesure du temps (médiane)


# =============================================================== 8.5 : métriques
def evaluate_retrieval(retrieved_ids: list[str], relevant_ids: dict[str, set[str]],
                       k: int = K) -> dict:
    """Métriques d'une question.

    retrieved_ids : identifiants des passages récupérés, dans l'ordre du classement.
    relevant_ids  : pour chaque passage de référence (= information nécessaire), l'ensemble
                    des identifiants de passages qui le contiennent.
    k             : nombre de résultats pris en compte.

    Precision@K = passages pertinents retrouvés / K
    Recall@K    = passages de référence retrouvés / nombre total de passages de référence
    RR          = 1 / rang du premier passage pertinent (0 si aucun)
    """
    top = retrieved_ids[:k]
    all_relevant = set().union(*relevant_ids.values()) if relevant_ids else set()
    hits = [cid in all_relevant for cid in top]
    found_refs = [ref for ref, ids in relevant_ids.items() if ids & set(top)]
    first = next((rank for rank, h in enumerate(hits, start=1) if h), None)
    return {
        "precision": sum(hits) / k,
        "recall": len(found_refs) / len(relevant_ids) if relevant_ids else 0.0,
        "rr": 1.0 / first if first else 0.0,
        "rang_1er_pertinent": first or 0,
    }


def mean_reciprocal_rank(rrs: list[float]) -> float:
    """MRR = (1/N) * somme des 1/r_i sur les N questions."""
    return float(np.mean(rrs)) if rrs else 0.0


# =============================================================== pertinence
def coverage(chunk: Chunk, doc_id: str, start: int, end: int) -> float:
    """Part de la zone [start, end) contenue dans le chunk."""
    if chunk.doc_id != doc_id:
        return 0.0
    inter = min(chunk.end, end) - max(chunk.start, start)
    return max(inter, 0) / (end - start)


def relevant_chunk_ids(question: Question, chunks: list[Chunk]) -> dict[str, set[str]]:
    """Pour une configuration : référence -> identifiants des chunks qui la contiennent."""
    out = {}
    for i, ref in enumerate(question.references, start=1):
        out[f"{question.id}-R{i}"] = {
            c.chunk_id for c in chunks
            if any(coverage(c, s.doc_id, s.start, s.end) >= MIN_COVERAGE for s in ref.spans)
        }
    return out


# =============================================================== protocole
def run(configs: list[str], models: list[str], questions: list[Question]):
    import pandas as pd

    per_q, summary = [], []
    exp_ids = {v: k for k, v in EXPERIMENTS.items()}
    for model in models:
        for config in configs:
            chunks = load_chunks(config)
            _, meta = get_chunk_embeddings(model, config)
            store = build_store(model, config, save=False)
            rel = {q.id: relevant_chunk_ids(q, chunks) for q in questions}

            # une question à la fois, pour mesurer le temps moyen par question.
            # Échauffement (GPU) puis médiane de N_REPEAT mesures : une mesure unique varie
            # de +/- 30 % d'une exécution à l'autre.
            for q in questions[:3]:
                search(store, [q.question], K)
            q_times, rows = [], []
            for q in questions:
                times = []
                for _ in range(N_REPEAT):
                    hits, t = search(store, [q.question], K)
                    times.append(t["encode_ms"] + t["search_ms"])
                q_times.append(float(np.median(times)))
                retrieved = [h.chunk.chunk_id for h in hits[0]]
                m = evaluate_retrieval(retrieved, rel[q.id], K)
                rows.append({
                    "exp": exp_ids.get((config, model), ""), "config": config,
                    "chunking": TECHNIQUES[config[0]], "modele": MODEL_LABELS[model],
                    "question": q.id, "categorie": q.categorie, **m,
                    "nb_refs": len(q.references),
                    "nb_refs_atteignables": sum(bool(v) for v in rel[q.id].values()),
                    "top1_source": hits[0][0].chunk.source, "top1_score": round(hits[0][0].score, 4),
                })
            per_q += rows
            df = pd.DataFrame(rows)
            summary.append({
                "exp": exp_ids.get((config, model), ""), "config": config,
                "chunking": TECHNIQUES[config[0]], "modele": MODEL_LABELS[model],
                "precision@5": df.precision.mean(), "recall@5": df.recall.mean(),
                "mrr": mean_reciprocal_rank(df.rr.tolist()),
                "hit@5": (df.rr > 0).mean(),               # questions avec >= 1 pertinent
                "nb_chunks": len(chunks),
                "temps_embedding_s": meta["encode_s"],
                "temps_index_ms": 1000 * store.build_s,
                "temps_requete_ms": float(np.mean(q_times)),
                "recall_max_atteignable": (df.nb_refs_atteignables / df.nb_refs).mean(),
            })
        unload_all()
    return pd.DataFrame(summary), pd.DataFrame(per_q)


def main() -> None:
    import pandas as pd

    pd.set_option("display.width", 200)
    docs = build_documents()
    questions = load_questions(docs)
    print(f"{len(questions)} questions, K = {K}, seuil de couverture = {MIN_COVERAGE:.0%}\n")

    t0 = time.perf_counter()
    summary, per_q = run(list(CONFIGS), list(MODELS), questions)
    print(f"Évaluation de {len(summary)} configurations en {time.perf_counter() - t0:.0f}s\n")

    summary.round(4).to_csv(RESULTS_DIR / "eval_resultats.csv", index=False, encoding="utf-8-sig")
    per_q.round(4).to_csv(RESULTS_DIR / "eval_par_question.csv", index=False, encoding="utf-8-sig")

    cols = ["exp", "chunking", "config", "modele", "precision@5", "recall@5", "mrr", "hit@5",
            "nb_chunks", "temps_requete_ms"]
    main_df = summary[summary.exp != ""].sort_values("exp")[cols]
    print("=== Matrice principale E01-E12 ===")
    print(main_df.round(3).to_string(index=False))

    for metric in ["recall@5", "mrr"]:
        print(f"\n=== {metric} : 15 configurations x 3 modèles ===")
        print(summary.pivot(index="config", columns="modele", values=metric)
              .reindex(list(CONFIGS))[list(MODEL_LABELS.values())].round(3).to_string())

    print("\n=== Recall@5 par catégorie de questions (matrice E01-E12) ===")
    sub = per_q[per_q.exp != ""]
    print(sub.pivot_table(index="exp", columns="categorie", values="recall", aggfunc="mean")
          [["definition", "mecanisme", "information_precise", "multi_documents"]]
          .round(2).to_string())

    reach = summary.recall_max_atteignable.min()
    print(f"\nRecall maximal atteignable (une référence peut-elle être couverte à 50 % "
          f"par un chunk ?) : minimum {reach:.2f} sur toutes les configurations")
    print("Tableaux : results/eval_resultats.csv, results/eval_par_question.csv")


if __name__ == "__main__":
    main()
