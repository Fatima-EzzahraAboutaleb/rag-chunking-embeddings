"""Exercice 4 : indexation vectorielle FAISS et recherche Top-K.

Usage :
    python src/indexing.py                       # construit les 12 index (4 chunkings x 3 modèles),
                                                 # vérifie les index, démonstration Top-5
    python src/indexing.py -q "Votre question"   # recherche libre sur toutes les configurations
    python src/indexing.py -q "..." -c P2 -m BGE-M3 -k 5

Principe :
    - IndexFlatIP (recherche exacte par produit scalaire) sur des vecteurs normalisés
      -> score = similarité cosinus.
    - La position i d'un vecteur dans l'index = la position i du chunk dans la liste des
      chunks de la configuration : FAISS renvoie des positions, on retrouve texte + métadonnées.
"""
from __future__ import annotations

import argparse
import time
from dataclasses import dataclass
from pathlib import Path

import faiss
import numpy as np

from chunking import TECHNIQUES, Chunk, load_chunks
from embeddings import (MODEL_LABELS, MODELS, encode_queries, get_chunk_embeddings, load_model,
                        sync)

ROOT = Path(__file__).resolve().parent.parent
INDEX_DIR = ROOT / "cache" / "index"
RESULTS_DIR = ROOT / "results"

# Matrice des expériences (Exercice 5) : une configuration par technique
RETAINED = {"C": "C3", "W": "W3", "S": "S3", "P": "P2"}
EXPERIMENTS = {
    f"E{i:02d}": (cfg, model)
    for i, (cfg, model) in enumerate(
        [(cfg, m) for cfg in RETAINED.values() for m in MODELS], start=1)
}
K = 5


@dataclass
class VectorStore:
    """Un index FAISS + la correspondance position -> chunk (texte et métadonnées)."""
    model: str
    config: str
    index: faiss.Index
    chunks: list[Chunk]
    build_s: float

    @property
    def size(self) -> int:
        return self.index.ntotal


@dataclass
class Hit:
    rank: int
    score: float
    chunk: Chunk


def build_store(model: str, config: str, save: bool = True) -> VectorStore:
    emb, _ = get_chunk_embeddings(model, config)   # embeddings calculés à l'Exercice 3 (cache)
    chunks = load_chunks(config)
    assert len(chunks) == emb.shape[0], "désalignement chunks / vecteurs"

    t0 = time.perf_counter()
    index = faiss.IndexFlatIP(emb.shape[1])
    index.add(np.ascontiguousarray(emb, dtype=np.float32))
    build_s = time.perf_counter() - t0

    assert index.ntotal == len(chunks), "nombre de vecteurs indexés incorrect"
    if save:
        INDEX_DIR.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(INDEX_DIR / f"{model}_{config}.faiss"))
    return VectorStore(model, config, index, chunks, build_s)


def search(store: VectorStore, questions: list[str], k: int = K) -> tuple[list[list[Hit]], dict]:
    """Encode les questions avec LE MÊME modèle que l'index, puis recherche Top-K."""
    load_model(store.model)  # chargement hors chronométrage
    sync()
    t0 = time.perf_counter()
    q = encode_queries(store.model, questions)
    sync()
    t1 = time.perf_counter()
    scores, ids = store.index.search(q, k)
    t2 = time.perf_counter()

    results = [[Hit(r + 1, float(s), store.chunks[i])
                for r, (s, i) in enumerate(zip(row_s, row_i)) if i != -1]
               for row_s, row_i in zip(scores, ids)]
    n = len(questions)
    timing = {"encode_ms": 1000 * (t1 - t0) / n, "search_ms": 1000 * (t2 - t1) / n}
    return results, timing


def format_hits(hits: list[Hit], width: int = 220) -> str:
    lines = []
    for h in hits:
        c = h.chunk
        sec = " | ".join(c.sections)
        txt = c.text.replace("\n", " ")
        txt = txt if len(txt) <= width else txt[:width] + " [...]"
        lines.append(f"  #{h.rank}  score={h.score:.4f}  {c.source}  §{sec}\n      « {txt} »")
    return "\n".join(lines)


DEMO_QUESTIONS = [
    "Qu'est-ce que le dossier médical partagé ?",
    "Quelle entreprise devait héberger les données du Health Data Hub ?",
    "Quel est le premier robot chirurgical et en quelle année a-t-il été développé ?",
]


def main() -> None:
    import pandas as pd

    parser = argparse.ArgumentParser()
    parser.add_argument("-q", "--question")
    parser.add_argument("-c", "--config", help="ex. P2 (défaut : les 4 retenues)")
    parser.add_argument("-m", "--model", choices=list(MODELS), help="défaut : les 3")
    parser.add_argument("-k", type=int, default=K)
    args = parser.parse_args()
    pd.set_option("display.width", 200)

    configs = [args.config] if args.config else list(RETAINED.values())
    models = [args.model] if args.model else list(MODELS)

    # ---------- 6.1 création et vérification des index
    print("=== Création des index FAISS (IndexFlatIP, vecteurs normalisés) ===")
    stores, rows = {}, []
    for exp, (cfg, model) in EXPERIMENTS.items():
        if cfg not in configs or model not in models:
            continue
        st = build_store(model, cfg)
        stores[(cfg, model)] = st
        rows.append({"exp": exp, "chunking": TECHNIQUES[cfg[0]], "config": cfg,
                     "embedding": MODEL_LABELS[model], "dim": st.index.d,
                     "nb_chunks": len(st.chunks), "nb_vecteurs": st.size,
                     "construction_ms": round(1000 * st.build_s, 2),
                     "taille_Mo": round(st.size * st.index.d * 4 / 1e6, 2)})
    for cfg in configs:                       # configuration hors matrice demandée en -c
        for model in models:
            if (cfg, model) not in stores:
                stores[(cfg, model)] = build_store(model, cfg)
    if rows:
        df = pd.DataFrame(rows)
        print(df.to_string(index=False))
        ok = (df.nb_chunks == df.nb_vecteurs).all()
        print(f"\nVérification nb vecteurs == nb chunks : {'OK' if ok else 'ERREUR'}")
        if not args.question:
            df.to_csv(RESULTS_DIR / "index_stats.csv", index=False, encoding="utf-8-sig")

    # ---------- 6.2 recherche Top-K
    questions = [args.question] if args.question else DEMO_QUESTIONS
    out = []
    for qi, question in enumerate(questions, start=1):
        out.append(f"\n{'=' * 100}\nQ{qi} : {question}\n{'=' * 100}")
        for (cfg, model), st in stores.items():
            hits, t = search(st, [question], args.k)
            out.append(f"\n--- {cfg} ({TECHNIQUES[cfg[0]]}) + {MODEL_LABELS[model]} | "
                       f"encodage {t['encode_ms']:.1f} ms, recherche {t['search_ms']:.2f} ms")
            out.append(format_hits(hits[0]))
    text = "\n".join(out)
    print(text)
    if not args.question:
        (RESULTS_DIR / "recherche_exemples.txt").write_text(text, encoding="utf-8")
        print("\nRésultats enregistrés : results/recherche_exemples.txt")


if __name__ == "__main__":
    main()
