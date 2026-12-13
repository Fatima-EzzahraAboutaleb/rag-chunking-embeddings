"""Exercice 3 : comparaison des modèles d'embedding.

Usage :
    python src/embeddings.py               # encode les 15 configurations avec les 3 modèles,
                                           # mesure dimension / temps / taille, test A-B-C
    python src/embeddings.py --sim-only    # seulement l'expérience de similarité A-B-C

Règles appliquées (identiques à l'indexation ET à la recherche) :
    - MiniLM  : aucun préfixe.
    - E5      : "passage: " devant les chunks, "query: " devant les questions
                (consigne officielle du modèle intfloat/multilingual-e5-base).
    - BGE-M3  : aucun préfixe pour la recherche dense (consigne du modèle).
    - Tous    : vecteurs normalisés (norme L2 = 1) -> produit scalaire = similarité cosinus.
Les embeddings sont mis en cache dans cache/emb/ pour ne pas réencoder à chaque exécution.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
EMB_DIR = ROOT / "cache" / "emb"
RESULTS_DIR = ROOT / "results"
FIG_DIR = RESULTS_DIR / "figures"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
BATCH_SIZE = 32


@dataclass(frozen=True)
class ModelSpec:
    key: str
    hf_id: str
    query_prefix: str = ""
    passage_prefix: str = ""


MODELS = {
    "MiniLM": ModelSpec("MiniLM", "sentence-transformers/all-MiniLM-L6-v2"),
    "E5": ModelSpec("E5", "intfloat/multilingual-e5-base", "query: ", "passage: "),
    "BGE-M3": ModelSpec("BGE-M3", "BAAI/bge-m3"),
}
MODEL_LABELS = {"MiniLM": "MiniLM", "E5": "Multilingual-E5", "BGE-M3": "BGE-M3"}

_LOADED: dict[str, SentenceTransformer] = {}


def sync() -> None:
    if DEVICE == "cuda":
        torch.cuda.synchronize()


def load_model(key: str) -> SentenceTransformer:
    """Charge le modèle une seule fois. Demi-précision (fp16) sur GPU pour tous les modèles
    (même traitement pour les 3 ; nécessaire pour BGE-M3 sur un GPU de 4 Go)."""
    if key not in _LOADED:
        t0 = time.perf_counter()
        model = SentenceTransformer(MODELS[key].hf_id, device=DEVICE)
        if DEVICE == "cuda":
            model.half()
        model.encode(["échauffement"], normalize_embeddings=True)  # initialisation CUDA
        sync()
        get_dim = getattr(model, "get_embedding_dimension", None) or \
            model.get_sentence_embedding_dimension
        print(f"[{key}] chargé en {time.perf_counter() - t0:.1f}s "
              f"(dim={get_dim()}, "
              f"max_seq_length={model.max_seq_length}, device={DEVICE})")
        _LOADED[key] = model
    return _LOADED[key]


def unload_all() -> None:
    _LOADED.clear()
    if DEVICE == "cuda":
        torch.cuda.empty_cache()


def encode(key: str, texts: list[str], kind: str) -> np.ndarray:
    """kind = 'query' ou 'passage' : le préfixe adapté est ajouté automatiquement."""
    spec = MODELS[key]
    prefix = spec.query_prefix if kind == "query" else spec.passage_prefix
    emb = load_model(key).encode(
        [prefix + t for t in texts], batch_size=BATCH_SIZE,
        normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False,
    )
    return emb.astype(np.float32)


def encode_queries(key: str, questions: list[str]) -> np.ndarray:
    return encode(key, questions, "query")


def encode_passages(key: str, texts: list[str]) -> np.ndarray:
    return encode(key, texts, "passage")


# ------------------------------------------------------------- cache des chunks
def emb_path(key: str, config: str) -> Path:
    return EMB_DIR / f"{key}_{config}.npy"


def get_chunk_embeddings(key: str, config: str, force: bool = False) -> tuple[np.ndarray, dict]:
    """Embeddings des chunks d'une configuration (calculés une fois, puis lus en cache).
    Retourne (matrice n x dim, infos de temps)."""
    from chunking import load_chunks

    import hashlib

    texts = [c.text for c in load_chunks(config)]
    # empreinte des textes : si le corpus ou le découpage change, le cache est invalidé
    digest = hashlib.sha1("\x00".join(texts).encode("utf-8")).hexdigest()

    path, meta_path = emb_path(key, config), emb_path(key, config).with_suffix(".json")
    if path.exists() and meta_path.exists() and not force:
        meta = json.loads(meta_path.read_text())
        if meta.get("sha1") == digest:
            return np.load(path), meta
        print(f"  [{key} {config}] chunks modifiés depuis le dernier encodage -> réencodage")

    load_model(key)
    sync()
    t0 = time.perf_counter()
    emb = encode_passages(key, texts)
    sync()
    elapsed = time.perf_counter() - t0

    EMB_DIR.mkdir(parents=True, exist_ok=True)
    np.save(path, emb)
    meta = {"model": key, "config": config, "n_chunks": len(texts), "dim": int(emb.shape[1]),
            "encode_s": round(elapsed, 3), "device": DEVICE, "sha1": digest}
    meta_path.write_text(json.dumps(meta))
    return emb, meta


# ------------------------------------------------------------- expérience 5.3
PHRASES = {
    "A": "Le machine learning permet aux machines d'apprendre à partir des données.",
    "B": "L'apprentissage automatique utilise des données pour apprendre des modèles.",
    "C": "La température du four doit être réglée à 180 degrés.",
}


def similarity_experiment() -> "pd.DataFrame":
    """Cosinus A-B, A-C, B-C pour chaque modèle.
    Tâche symétrique (phrase vs phrase) : pour E5 on utilise 'query: ' des deux côtés,
    comme le recommande le modèle. On montre aussi E5 sans préfixe pour comparaison."""
    import pandas as pd

    rows = []
    variants = [("MiniLM", "query"), ("E5", "query"), ("E5", "none"), ("BGE-M3", "query")]
    for key, mode in variants:
        texts = list(PHRASES.values())
        if mode == "none":
            emb = load_model(key).encode(texts, normalize_embeddings=True)
            label = f"{MODEL_LABELS[key]} (sans préfixe)"
        else:
            emb = encode_queries(key, texts)
            label = MODEL_LABELS[key] + (" (query:)" if key == "E5" else "")
        s = emb @ emb.T
        ab, ac, bc = s[0, 1], s[0, 2], s[1, 2]
        rows.append({"modele": label, "cos(A,B)": round(float(ab), 4),
                     "cos(A,C)": round(float(ac), 4), "cos(B,C)": round(float(bc), 4),
                     "ecart": round(float(ab - max(ac, bc)), 4)})
    return pd.DataFrame(rows)


def plot_similarity(df) -> None:
    import matplotlib.pyplot as plt

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    pairs = ["cos(A,B)", "cos(A,C)", "cos(B,C)"]
    x = np.arange(len(df))
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for i, (p, color) in enumerate(zip(pairs, ["#55A868", "#C44E52", "#DD8452"])):
        bars = ax.bar(x + (i - 1) * 0.26, df[p], 0.26, label=p, color=color)
        ax.bar_label(bars, fmt="%.2f", fontsize=7)
    ax.set_xticks(x, df.modele, fontsize=9)
    ax.set_ylabel("similarité cosinus")
    ax.set_ylim(0, 1.05)
    ax.set_title("Similarité A (ML) / B (apprentissage automatique) / C (four)")
    ax.legend(frameon=False)
    fig.tight_layout()
    path = FIG_DIR / "similarite_ABC.png"
    fig.savefig(path, dpi=150)
    print(f"Figure : {path.relative_to(ROOT)}")


# ------------------------------------------------------------- main
def main() -> None:
    import pandas as pd
    from chunking import CONFIGS

    parser = argparse.ArgumentParser()
    parser.add_argument("--sim-only", action="store_true")
    parser.add_argument("--force", action="store_true", help="réencoder même si en cache")
    args = parser.parse_args()
    pd.set_option("display.width", 200)
    RESULTS_DIR.mkdir(exist_ok=True)

    # --- 5.3 similarité A/B/C
    print("=== Expérience de similarité sémantique (5.3) ===")
    for k, v in PHRASES.items():
        print(f"  {k} : {v}")
    sim = similarity_experiment()
    print("\n" + sim.to_string(index=False))
    sim.to_csv(RESULTS_DIR / "similarite_ABC.csv", index=False, encoding="utf-8-sig")
    plot_similarity(sim)
    unload_all()
    if args.sim_only:
        return

    # --- 5.2 encodage de tous les chunks
    print("\n=== Encodage des chunks (5.2) ===")
    rows = []
    for key in MODELS:
        for config in CONFIGS:
            emb, meta = get_chunk_embeddings(key, config, force=args.force)
            # 5.2.5 compatibilité : vecteurs normalisés et même dimension que les requêtes
            q = encode_queries(key, ["Qu'est-ce que le dossier médical partagé ?"])
            assert q.shape[1] == emb.shape[1], "dimension requête != dimension passages"
            assert np.allclose(np.linalg.norm(emb, axis=1), 1, atol=1e-2), "non normalisé"
            rows.append({
                "modele": MODEL_LABELS[key], "config": config, "nb_chunks": meta["n_chunks"],
                "dim": meta["dim"], "temps_s": meta["encode_s"],
                "ms_par_chunk": round(1000 * meta["encode_s"] / meta["n_chunks"], 2),
                "taille_Mo": round(emb.nbytes / 1e6, 2),
            })
            print(f"  {key:6} {config}: {meta['n_chunks']:5d} chunks, dim {meta['dim']}, "
                  f"{meta['encode_s']:.2f}s")
        unload_all()  # libère la mémoire GPU avant le modèle suivant

    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "embeddings_stats.csv", index=False, encoding="utf-8-sig")

    summary = df.groupby("modele", sort=False).agg(
        dim=("dim", "first"), chunks_encodes=("nb_chunks", "sum"),
        temps_total_s=("temps_s", "sum"), ms_par_chunk=("ms_par_chunk", "mean"),
        taille_totale_Mo=("taille_Mo", "sum"),
    ).round(2)
    print("\n=== Résumé par modèle ===")
    print(summary.to_string())

    retained = df[df.config.isin(["C3", "W3", "S3", "P2"])]
    print("\n=== Configurations retenues (temps en s / taille en Mo) ===")
    print(retained.pivot(index="config", columns="modele", values="temps_s").to_string())
    print(retained.pivot(index="config", columns="modele", values="taille_Mo").to_string())
    print("\nTableaux : results/embeddings_stats.csv, results/similarite_ABC.csv")


if __name__ == "__main__":
    main()
