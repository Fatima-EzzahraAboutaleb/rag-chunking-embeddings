"""Exercice 2 : les quatre techniques de chunking.

Usage :
    python src/chunking.py          # applique les 16 configurations, affiche les statistiques,
                                    # des exemples, et sauvegarde tableaux + figures

Principe commun aux 4 techniques
--------------------------------
Chaque document est reconstitué en un texte complet (sections séparées par une ligne vide).
Tous les découpages s'appliquent à ce MÊME texte, ce qui rend les techniques comparables.
Chaque chunk conserve :
    - ses métadonnées (doc_id, source, sections couvertes) ;
    - sa position exacte [start, end) dans le texte du document.
Les positions servent à l'évaluation (Exercice 6) : un passage de référence est défini par
une zone du document, pas par un indice de chunk propre à une configuration.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from nltk.tokenize.punkt import PunktTokenizer

from loader import read_clean_corpus

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_DIR = ROOT / "cache" / "chunks"
RESULTS_DIR = ROOT / "results"
FIG_DIR = RESULTS_DIR / "figures"

SEP = "\n\n"  # séparateur entre sections et entre paragraphes


# =============================================================== structures
@dataclass
class Document:
    doc_id: str
    source: str
    text: str
    sections: list[tuple[int, int, str]]  # (start, end, nom de section)

    def sections_between(self, start: int, end: int) -> list[str]:
        return [name for s, e, name in self.sections if s < end and e > start]


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    source: str
    start: int
    end: int
    text: str
    sections: list[str] = field(default_factory=list)

    @property
    def n_chars(self) -> int:
        return len(self.text)

    @property
    def n_words(self) -> int:
        return len(self.text.split())


def build_documents(records: list[dict] | None = None) -> list[Document]:
    """Regroupe les sections nettoyées (corpus_clean.jsonl) en documents complets."""
    records = records if records is not None else read_clean_corpus()
    docs: dict[str, Document] = {}
    for r in records:
        d = docs.setdefault(r["doc_id"], Document(r["doc_id"], r["source"], "", []))
        if d.text:
            d.text += SEP
        start = len(d.text)
        d.text += r["text"]
        section = r.get("section") or (f"page {r['page']}" if r.get("page") else "")
        d.sections.append((start, len(d.text), section))
    return list(docs.values())


def make_chunk(doc: Document, start: int, end: int, idx: int, prefix: str) -> Chunk | None:
    """Crée un chunk à partir d'une zone du document (espaces de bord retirés)."""
    raw = doc.text[start:end]
    lstrip = len(raw) - len(raw.lstrip())
    rstrip = len(raw) - len(raw.rstrip())
    start, end = start + lstrip, end - rstrip
    if end <= start:
        return None
    return Chunk(
        chunk_id=f"{prefix}-{doc.doc_id}-{idx:04d}",
        doc_id=doc.doc_id, source=doc.source, start=start, end=end,
        text=doc.text[start:end], sections=doc.sections_between(start, end),
    )


def sliding_windows(n_units: int, size: int, overlap: int):
    """Fenêtres glissantes [i, j) sur n_units unités, pas = size - overlap."""
    if not 0 <= overlap < size:
        raise ValueError("Il faut 0 <= overlap < size")
    step = size - overlap
    i = 0
    while i < n_units:
        j = min(i + size, n_units)
        yield i, j
        if j == n_units:
            break
        i += step


# =============================================================== unités de texte
def word_spans(text: str, offset: int = 0) -> list[tuple[int, int]]:
    """Positions de chaque mot (suite de caractères non blancs)."""
    return [(m.start() + offset, m.end() + offset) for m in re.finditer(r"\S+", text)]


def paragraph_spans(doc: Document) -> list[tuple[int, int]]:
    """Paragraphes = blocs séparés par une ligne vide."""
    spans, pos = [], 0
    for block in doc.text.split(SEP):
        if block.strip():
            spans.append((pos, pos + len(block)))
        pos += len(block) + len(SEP)
    return spans


_SENT_TOKENIZER: PunktTokenizer | None = None


def sentence_tokenizer() -> PunktTokenizer:
    global _SENT_TOKENIZER
    if _SENT_TOKENIZER is None:
        _SENT_TOKENIZER = PunktTokenizer("french")
        # Abréviations françaises fréquentes que Punkt prendrait pour des fins de phrase
        _SENT_TOKENIZER._params.abbrev_types.update({
            "dr", "pr", "p", "ex", "cf", "m", "mme", "mm", "art", "env", "vol", "éd",
            "fig", "av", "apr", "j.-c", "n°", "no", "st", "ste", "dir", "coll", "al",
        })
    return _SENT_TOKENIZER


def sentence_spans(doc: Document) -> list[tuple[int, int]]:
    """Phrases, découpées à l'intérieur de chaque paragraphe (une phrase ne traverse
    jamais une frontière de paragraphe, ce qui gère aussi les éléments de liste sans point)."""
    tok = sentence_tokenizer()
    spans = []
    for ps, pe in paragraph_spans(doc):
        spans += [(ps + a, ps + b) for a, b in tok.span_tokenize(doc.text[ps:pe])]
    return spans


# =============================================================== technique 1
def chunk_by_chars(doc: Document, size: int, overlap: int = 0, prefix: str = "C") -> list[Chunk]:
    """Fenêtre fixe de `size` caractères, sans tenir compte des mots ni des phrases."""
    chunks = []
    for i, j in sliding_windows(len(doc.text), size, overlap):
        c = make_chunk(doc, i, j, len(chunks), prefix)
        if c:
            chunks.append(c)
    return chunks


# =============================================================== technique 2
def chunk_by_words(doc: Document, size: int, overlap: int = 0, prefix: str = "W") -> list[Chunk]:
    """Groupes de `size` mots ; le texte d'origine (ponctuation, sauts de ligne) est conservé."""
    words = word_spans(doc.text)
    chunks = []
    for i, j in sliding_windows(len(words), size, overlap):
        c = make_chunk(doc, words[i][0], words[j - 1][1], len(chunks), prefix)
        if c:
            chunks.append(c)
    return chunks


# =============================================================== technique 3
def chunk_by_sentences(doc: Document, n_sentences: int, overlap: int = 0,
                       prefix: str = "S") -> list[Chunk]:
    """Groupes de `n_sentences` phrases consécutives ; overlap en nombre de phrases."""
    sents = sentence_spans(doc)
    chunks = []
    for i, j in sliding_windows(len(sents), n_sentences, overlap):
        c = make_chunk(doc, sents[i][0], sents[j - 1][1], len(chunks), prefix)
        if c:
            chunks.append(c)
    return chunks


# =============================================================== technique 4
def _pack(spans: list[tuple[int, int]], max_chars: int) -> list[tuple[int, int]]:
    """Regroupe des unités consécutives tant que la zone ne dépasse pas max_chars."""
    groups, cur = [], None
    for s, e in spans:
        if cur and e - cur[0] <= max_chars:
            cur = (cur[0], e)
        else:
            if cur:
                groups.append(cur)
            cur = (s, e)
    if cur:
        groups.append(cur)
    return groups


def _split_long_paragraph(doc: Document, ps: int, pe: int, max_chars: int) -> list[tuple[int, int]]:
    """Règle de subdivision d'un paragraphe trop long :
    1) on le redécoupe en phrases, regroupées jusqu'à max_chars ;
    2) si une phrase seule dépasse encore max_chars, on la coupe par groupes de mots."""
    tok = sentence_tokenizer()
    sents = [(ps + a, ps + b) for a, b in tok.span_tokenize(doc.text[ps:pe])]
    pieces = []
    for s, e in _pack(sents, max_chars):
        if e - s <= max_chars:
            pieces.append((s, e))
        else:
            pieces += _pack(word_spans(doc.text[s:e], offset=s), max_chars)
    return pieces


def chunk_by_paragraphs(doc: Document, max_chars: int = 1000, prefix: str = "P") -> list[Chunk]:
    """Regroupe des paragraphes consécutifs d'une MÊME section jusqu'à max_chars.

    - Les frontières de paragraphes sont toujours respectées.
    - Un chunk ne traverse jamais une frontière de section (structure du document).
    - Un paragraphe > max_chars est subdivisé (voir _split_long_paragraph).
    """
    chunks = []
    for sec_start, sec_end, _ in doc.sections:
        units = []
        for ps, pe in paragraph_spans(doc):
            if ps >= sec_start and pe <= sec_end:
                units += ([(ps, pe)] if pe - ps <= max_chars
                          else _split_long_paragraph(doc, ps, pe, max_chars))
        for s, e in _pack(units, max_chars):
            c = make_chunk(doc, s, e, len(chunks), prefix)
            if c:
                chunks.append(c)
    return chunks


# =============================================================== configurations
CONFIGS = {
    # Technique 1 : caractères (taille, overlap)
    "C1": (chunk_by_chars, dict(size=200, overlap=0)),
    "C2": (chunk_by_chars, dict(size=500, overlap=0)),
    "C3": (chunk_by_chars, dict(size=500, overlap=100)),
    "C4": (chunk_by_chars, dict(size=1000, overlap=200)),
    # Technique 2 : mots
    "W1": (chunk_by_words, dict(size=50, overlap=0)),
    "W2": (chunk_by_words, dict(size=100, overlap=0)),
    "W3": (chunk_by_words, dict(size=100, overlap=20)),
    "W4": (chunk_by_words, dict(size=200, overlap=40)),
    # Technique 3 : phrases
    "S1": (chunk_by_sentences, dict(n_sentences=3, overlap=0)),
    "S2": (chunk_by_sentences, dict(n_sentences=5, overlap=0)),
    "S3": (chunk_by_sentences, dict(n_sentences=5, overlap=1)),
    "S4": (chunk_by_sentences, dict(n_sentences=8, overlap=2)),
    # Technique 4 : paragraphes (taille maximale en caractères)
    "P1": (chunk_by_paragraphs, dict(max_chars=500)),
    "P2": (chunk_by_paragraphs, dict(max_chars=1000)),
    "P3": (chunk_by_paragraphs, dict(max_chars=1500)),
}

TECHNIQUES = {"C": "Character-based", "W": "Word-based", "S": "Sentence-based", "P": "Paragraph-based"}


def run_config(name: str, docs: list[Document]) -> list[Chunk]:
    fn, params = CONFIGS[name]
    return [c for d in docs for c in fn(d, **params, prefix=name)]


def save_chunks(name: str, chunks: list[Chunk]) -> Path:
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)
    path = CHUNKS_DIR / f"{name}.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(asdict(c), ensure_ascii=False) + "\n")
    return path


def load_chunks(name: str) -> list[Chunk]:
    path = CHUNKS_DIR / f"{name}.jsonl"
    if not path.exists():
        chunks = run_config(name, build_documents())
        save_chunks(name, chunks)
        return chunks
    with path.open(encoding="utf-8") as f:
        return [Chunk(**json.loads(line)) for line in f]


# =============================================================== statistiques
def cuts_word(c: Chunk, doc: Document) -> bool:
    """Le chunk commence ou finit au milieu d'un mot."""
    t = doc.text
    at_start = c.start > 0 and t[c.start - 1].isalnum() and t[c.start].isalnum()
    at_end = c.end < len(t) and t[c.end - 1].isalnum() and t[c.end].isalnum()
    return at_start or at_end


def ends_with_punct(c: Chunk) -> bool:
    """Le chunk se termine par une fin de phrase (ponctuation forte)."""
    return c.text.rstrip()[-1] in '.!?»":;)'


def stats(name: str, chunks: list[Chunk], docs: dict[str, Document]) -> dict:
    import numpy as np

    chars = np.array([c.n_chars for c in chunks])
    words = np.array([c.n_words for c in chunks])
    pct = lambda flags: round(100 * float(np.mean(flags)), 1)
    _, params = CONFIGS[name]
    return {
        "config": name,
        "technique": TECHNIQUES[name[0]],
        "parametres": ", ".join(f"{k}={v}" for k, v in params.items()),
        "nb_chunks": len(chunks),
        "car_moy": round(chars.mean(), 1), "car_min": int(chars.min()), "car_max": int(chars.max()),
        "mots_moy": round(words.mean(), 1), "mots_min": int(words.min()), "mots_max": int(words.max()),
        # indicateurs de cohérence
        "%_mot_coupe": pct([cuts_word(c, docs[c.doc_id]) for c in chunks]),
        "%_fin_phrase": pct([ends_with_punct(c) for c in chunks]),
        "%_multi_sections": pct([len(c.sections) > 1 for c in chunks]),
        "car_total": int(chars.sum()),
    }


def show_examples(name: str, chunks: list[Chunk], n: int = 3, width: int = 350) -> None:
    """Trois chunks représentatifs : le plus court, un de taille médiane, le plus long
    (pris hors dernier chunk de document, souvent tronqué)."""
    ordered = sorted(chunks, key=lambda c: c.n_chars)
    picks = [ordered[0], ordered[len(ordered) // 2], ordered[-1]][:n]
    print(f"\n----- Exemples {name} ({TECHNIQUES[name[0]]}, {CONFIGS[name][1]}) -----")
    for label, c in zip(["plus court", "médian", "plus long"], picks):
        txt = c.text.replace("\n", " ⏎ ")
        txt = txt if len(txt) <= width else txt[:width] + " [...]"
        print(f"[{label}] {c.chunk_id} | {c.source} | sections={c.sections} | "
              f"{c.n_chars} car., {c.n_words} mots\n  « {txt} »")


def plot_stats(df) -> None:
    import matplotlib.pyplot as plt

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    colors = {"C": "#4C72B0", "W": "#DD8452", "S": "#55A868", "P": "#C44E52"}
    c = [colors[x[0]] for x in df.config]

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    axes[0].bar(df.config, df.nb_chunks, color=c)
    axes[0].set_title("Nombre de chunks par configuration")
    axes[0].set_ylabel("chunks")
    for x, y in zip(df.config, df.nb_chunks):
        axes[0].text(x, y, str(y), ha="center", va="bottom", fontsize=8)

    axes[1].bar(df.config, df.car_moy, color=c)
    axes[1].errorbar(df.config, df.car_moy,
                     yerr=[df.car_moy - df.car_min, df.car_max - df.car_moy],
                     fmt="none", ecolor="black", capsize=3, lw=1)
    axes[1].set_title("Taille des chunks (moyenne, barres = min/max)")
    axes[1].set_ylabel("caractères")

    handles = [plt.Rectangle((0, 0), 1, 1, color=v) for v in colors.values()]
    fig.legend(handles, TECHNIQUES.values(), loc="lower center", ncol=4, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    path = FIG_DIR / "chunking_stats.png"
    fig.savefig(path, dpi=150)
    print(f"Figure : {path.relative_to(ROOT)}")


# =============================================================== main
if __name__ == "__main__":
    import pandas as pd

    docs = build_documents()
    print(f"{len(docs)} documents, {sum(len(d.text) for d in docs):,} caractères\n")

    docs_by_id = {d.doc_id: d for d in docs}
    rows, all_chunks = [], {}
    for name in CONFIGS:
        chunks = run_config(name, docs)
        save_chunks(name, chunks)
        all_chunks[name] = chunks
        rows.append(stats(name, chunks, docs_by_id))

    df = pd.DataFrame(rows)
    pd.set_option("display.width", 200)
    # Deux tableaux étroits, lisibles dans un terminal (captures d'écran)
    print("=== Tableau 1 : nombre et taille des chunks ===")
    print(df[["config", "technique", "nb_chunks", "car_moy", "car_min", "car_max",
              "mots_moy", "mots_min", "mots_max"]].to_string(index=False))
    print("\n=== Tableau 2 : cohérence des chunks (%) ===")
    print(df[["config", "parametres", "%_mot_coupe", "%_fin_phrase", "%_multi_sections"]]
          .rename(columns={"%_mot_coupe": "mot coupé", "%_fin_phrase": "fin de phrase",
                           "%_multi_sections": "multi-sections"})
          .to_string(index=False))

    long_pars = sum(e - s > 1000 for d in docs for s, e in paragraph_spans(d))
    n_pars = sum(len(paragraph_spans(d)) for d in docs)
    n_sents = sum(len(sentence_spans(d)) for d in docs)
    print(f"\nCorpus : {n_pars} paragraphes (dont {long_pars} > 1000 car., subdivisés en P2), "
          f"{n_sents} phrases")

    RESULTS_DIR.mkdir(exist_ok=True)
    df.to_csv(RESULTS_DIR / "chunking_stats.csv", index=False, encoding="utf-8-sig")
    print(f"\nTableau : results/chunking_stats.csv")

    for name in ["C3", "W3", "S3", "P2"]:  # une configuration par technique
        show_examples(name, all_chunks[name])

    plot_stats(df)
