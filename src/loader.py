"""Exercice 1 : chargement, nettoyage et inspection du corpus.

Usage :
    python src/loader.py            # charge data/corpus, nettoie, sauvegarde, affiche un aperçu

Sortie : data/corpus_clean.jsonl  (une ligne = une page/section avec ses métadonnées)
"""
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "data" / "corpus"
OUTPUT = ROOT / "data" / "corpus_clean.jsonl"


# ---------------------------------------------------------------- extraction
def extract_pdf(path: Path) -> list[dict]:
    """Une entrée par page, avec le numéro de page (1-indexé)."""
    reader = PdfReader(path)
    return [
        {"source": path.name, "page": i + 1, "section": None, "raw": page.extract_text() or ""}
        for i, page in enumerate(reader.pages)
    ]


HEADING = re.compile(r"^(=+)\s*(.+?)\s*=+\s*$")


def extract_txt(path: Path) -> list[dict]:
    """Un TXT n'a pas de pages : on découpe par sections « == Titre == » si présentes.

    La métadonnée 'section' contient le chemin hiérarchique, ex. « Histoire > En France ».
    Le niveau 1 (« = Titre du document = ») correspond à l'introduction.
    """
    raw = path.read_text(encoding="utf-8", errors="replace")
    entries, path_stack, buf = [], [], []

    def flush():
        if buf:
            section = " > ".join(path_stack[1:]) or "Introduction"
            entries.append({"source": path.name, "page": None, "section": section,
                            "raw": "\n".join(buf)})
            buf.clear()

    for line in raw.splitlines():
        m = HEADING.match(line.strip())
        if m:
            flush()
            level = len(m.group(1))
            path_stack[:] = path_stack[: level - 1] + [m.group(2)]
        else:
            buf.append(line)
    flush()
    return entries


# ---------------------------------------------------------------- nettoyage
PAGE_NUMBER = re.compile(r"^\s*(page\s*)?\d+(\s*(/|sur|of)\s*\d+)?\s*$", re.IGNORECASE)


def find_repeated_lines(pages: list[str], min_ratio: float = 0.5) -> set[str]:
    """En-têtes / pieds de page : lignes identiques présentes sur > min_ratio des pages."""
    if len(pages) < 3:
        return set()
    counts = Counter()
    for text in pages:
        counts.update({ln.strip() for ln in text.splitlines() if ln.strip()})
    return {ln for ln, c in counts.items() if c / len(pages) > min_ratio and len(ln) < 120}


def clean_text(text: str, repeated: set[str] = frozenset()) -> str:
    # 1. Normalisation Unicode (accents composés, ligatures "ﬁ" -> "fi")
    text = unicodedata.normalize("NFKC", text)
    # 2. Caractères de contrôle invisibles (sauf \n et \t)
    text = "".join(ch for ch in text if ch in "\n\t" or unicodedata.category(ch)[0] != "C")
    text = text.replace("\t", " ").replace(" ", " ")

    # 3. Suppression des en-têtes/pieds répétés et des numéros de page seuls
    lines = [ln.rstrip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln.strip() not in repeated and not PAGE_NUMBER.match(ln)]

    # 4. Recollage des mots coupés en fin de ligne : "appren-\ntissage" -> "apprentissage"
    text = "\n".join(lines)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)

    # 5. Reconstruction des paragraphes :
    #    ligne vide = frontière de paragraphe ; sinon on recolle les lignes
    #    sauf si la ligne précédente finit une phrase ET est courte (fin de paragraphe PDF).
    lines = text.split("\n")
    widths = [len(ln) for ln in lines if ln.strip()]
    # largeur d'une ligne "pleine" (80e percentile, robuste aux lignes courtes)
    typical = sorted(widths)[int(len(widths) * 0.8)] if widths else 0
    out, last_line = [], ""  # last_line = dernière ligne physique (pas le paragraphe recollé)
    for ln in lines:
        s = ln.strip()
        if not s:
            if out and out[-1] != "":
                out.append("")
            last_line = ""
            continue
        if not out or out[-1] == "":
            out.append(s)
        else:
            is_list_item = re.match(r"^([-•*▪◦]|\d+[.)])\s", s)
            # ligne précédente courte = elle s'est arrêtée avant la marge -> fin de
            # paragraphe, titre ou élément de liste
            prev_short = len(last_line) < 0.7 * typical
            if is_list_item or prev_short:
                out.extend(["", s])  # nouveau paragraphe
            else:
                out[-1] = out[-1] + " " + s
        last_line = s

    text = "\n".join(out)
    # 6. Espaces multiples -> un espace ; 3+ sauts de ligne -> 2
    text = re.sub(r"[ ]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ---------------------------------------------------------------- pipeline
def load_corpus(corpus_dir: Path = CORPUS_DIR) -> list[dict]:
    files = sorted(p for p in corpus_dir.iterdir() if p.suffix.lower() in {".pdf", ".txt"})
    if not files:
        raise SystemExit(f"Aucun PDF/TXT trouvé dans {corpus_dir}")

    records = []
    for doc_idx, path in enumerate(files, start=1):
        pages = extract_pdf(path) if path.suffix.lower() == ".pdf" else extract_txt(path)
        repeated = find_repeated_lines([p["raw"] for p in pages])
        for p in pages:
            text = clean_text(p["raw"], repeated)
            if len(text) < 30:  # page vide / image seule
                continue
            records.append({
                "doc_id": f"D{doc_idx:02d}",
                "source": p["source"],
                "page": p["page"],
                "section": p["section"],
                "n_chars": len(text),
                "n_words": len(text.split()),
                "text": text,
            })
    return records


def inspect(records: list[dict], n_samples: int = 3) -> None:
    import pandas as pd

    df = pd.DataFrame(records)
    summary = (
        df.groupby(["doc_id", "source"])
        .agg(sections=("text", "count"), caracteres=("n_chars", "sum"), mots=("n_words", "sum"))
        .reset_index()
    )
    print("\n=== Résumé du corpus ===")
    print(summary.to_string(index=False))
    print(f"\nTotal : {summary.shape[0]} documents | {len(df)} pages/sections | "
          f"{df.n_chars.sum():,} caractères | {df.n_words.sum():,} mots")

    print("\n=== Extraits pour vérification ===")
    for r in df.sample(min(n_samples, len(df)), random_state=42).to_dict("records"):
        loc = f"page {r['page']}" if r["page"] else f"section « {r['section']} »"
        print(f"\n--- {r['source']} | {loc} ---")
        print(r["text"][:600] + (" [...]" if len(r["text"]) > 600 else ""))

    # Alertes utiles pour l'inspection
    suspects = df[df.n_words < 40]
    if len(suspects):
        print(f"\n[!] {len(suspects)} page(s)/section(s) très courte(s) (< 40 mots) : à vérifier (normal pour une courte section)")
    weird = df[df.text.str.contains(r"[�]|(?:\w-\s\w)", regex=True)]
    if len(weird):
        print(f"[!] {len(weird)} page(s) avec caractères suspects (� ou césures restantes)")


def save(records: list[dict], path: Path = OUTPUT) -> None:
    with path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"\nCorpus nettoyé sauvegardé : {path.relative_to(ROOT)}")


def read_clean_corpus(path: Path = OUTPUT) -> list[dict]:
    """À utiliser dans les étapes suivantes (chunking, etc.)."""
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


if __name__ == "__main__":
    recs = load_corpus()
    inspect(recs)
    save(recs)
