"""Exercice 5.3 : jeu de 20 questions de référence et localisation des passages pertinents.

Usage :
    python src/questions.py      # vérifie que chaque référence est trouvée dans le corpus,
                                 # affiche le jeu de questions et le sauvegarde en tableau

Format (data/questions.json) :
    question -> références ; une référence = UNE information nécessaire à la réponse,
    située dans un document source, décrite par une ou plusieurs phrases exactes du corpus
    (variantes équivalentes : il suffit d'en retrouver une).

Les références sont des ZONES DE TEXTE [start, end) dans le document, et non des indices de
chunks : elles restent valables quelle que soit la technique de découpage (point de vigilance
de l'Exercice 6).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from chunking import Document, build_documents

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_FILE = ROOT / "data" / "questions.json"
RESULTS_DIR = ROOT / "results"

CATEGORIES = {
    "definition": "Définition",
    "mecanisme": "Mécanisme / fonctionnement",
    "information_precise": "Information précise",
    "multi_documents": "Combinaison de plusieurs documents",
}


@dataclass
class Span:
    doc_id: str
    start: int
    end: int


@dataclass
class Reference:
    source: str
    evidence: list[str]
    spans: list[Span]          # une zone par variante


@dataclass
class Question:
    id: str
    categorie: str
    question: str
    reponse_attendue: str
    references: list[Reference]


def find_all(doc: Document, evidence: str) -> list[Span]:
    """Recherche exacte, insensible aux différences d'espaces (le nettoyage a pu les réduire)."""
    pattern = r"\s+".join(re.escape(tok) for tok in evidence.split())
    return [Span(doc.doc_id, m.start(), m.end()) for m in re.finditer(pattern, doc.text)]


def load_questions(docs: list[Document] | None = None, strict: bool = True) -> list[Question]:
    docs = docs if docs is not None else build_documents()
    by_source = {d.source: d for d in docs}
    raw = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))["questions"]

    questions, errors = [], []
    for q in raw:
        refs = []
        for r in q["references"]:
            doc = by_source.get(r["source"])
            if doc is None:
                errors.append(f"{q['id']}: document introuvable {r['source']}")
                continue
            spans = []
            for ev in r["evidence"]:
                found = find_all(doc, ev)
                if len(found) != 1:
                    errors.append(f"{q['id']}: {len(found)} occurrence(s) dans {r['source']} "
                                  f"de « {ev[:70]}... »")
                spans += found[:1]
            refs.append(Reference(r["source"], r["evidence"], spans))
        questions.append(Question(q["id"], q["categorie"], q["question"],
                                  q["reponse_attendue"], refs))
    if errors and strict:
        raise ValueError("Références invalides :\n  " + "\n  ".join(errors))
    return questions


def main() -> None:
    import pandas as pd

    docs = build_documents()
    questions = load_questions(docs)

    rows = []
    for q in questions:
        sources = sorted({r.source for r in q.references})
        rows.append({
            "id": q.id, "categorie": CATEGORIES[q.categorie], "question": q.question,
            "nb_references": len(q.references), "nb_documents": len(sources),
            "documents": " ; ".join(s.removesuffix(".txt") for s in sources),
        })
    df = pd.DataFrame(rows)

    print(f"{len(questions)} questions, {sum(len(q.references) for q in questions)} références, "
          f"{sum(len(r.spans) for q in questions for r in q.references)} passages localisés "
          f"-> toutes les références sont trouvées exactement une fois dans leur document.\n")
    print(df.groupby("categorie", sort=False).size().rename("nb_questions").to_string(), "\n")
    # affichage compact (captures d'écran) : catégorie abrégée, documents par identifiant
    short = {"definition": "DEF", "mecanisme": "MEC", "information_precise": "INFO",
             "multi_documents": "MULTI"}
    doc_ids = {d.source: d.doc_id for d in docs}
    compact = pd.DataFrame([{
        "id": q.id, "cat": short[q.categorie],
        "question": q.question if len(q.question) <= 70 else q.question[:67] + "...",
        "refs": len(q.references),
        "docs": ",".join(sorted({doc_ids[r.source] for r in q.references})),
    } for q in questions])
    pd.set_option("display.width", 200, "display.max_colwidth", 80)
    print(compact.to_string(index=False))
    print("\nDEF = définition, MEC = mécanisme, INFO = information précise, "
          "MULTI = plusieurs documents")

    covered = sorted({r.source for q in questions for r in q.references})
    print(f"\nDocuments couverts par au moins une question : {len(covered)} / {len(docs)}")

    df.to_csv(RESULTS_DIR / "questions.csv", index=False, encoding="utf-8-sig")
    print("Tableau : results/questions.csv")


if __name__ == "__main__":
    main()
