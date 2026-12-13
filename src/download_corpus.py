"""Télécharge le corpus « Santé numérique » depuis Wikipédia (FR) en fichiers TXT.

Usage :  python src/download_corpus.py

- Texte brut via l'API MediaWiki (prop=extracts, explaintext) : pas d'erreurs d'extraction PDF.
- Les titres de sections sont conservés sous la forme « == Section == » (métadonnée "section").
- Les sections sans contenu informatif (Références, Voir aussi, Liens externes...) sont retirées.
- La liste des sources (URL, révision, date) est écrite dans data/sources.csv.
Licence des textes : CC BY-SA 4.0 (Wikipédia) -> à citer dans le compte rendu.
"""
import csv
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "corpus"
API = "https://fr.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "rag-tp-student/1.0 (educational project)"}

ARTICLES = [
    "E-santé",
    "Télémédecine",
    "Dossier médical partagé",
    "Mon espace santé",
    "Dossier patient informatisé",
    "Données de santé",
    "Health Data Hub",
    "Certification des hébergeurs de données de santé",
    "Carte Vitale",
    "Intelligence artificielle dans la santé",
    "MHealth",
    "Quantified self",
    "Robot médical",
    "Imagerie médicale",
    "Médecine personnalisée",
    "Fast Healthcare Interoperability Resources",
    "Health Level 7",
]

DROP_SECTIONS = {
    "notes et références", "références", "notes", "voir aussi", "liens externes",
    "articles connexes", "bibliographie", "annexes", "sources", "lien externe",
    "notes & références", "notes et sources", "références et notes",
}


def fetch(title: str, retries: int = 6) -> dict:
    params = {
        "action": "query", "titles": title, "prop": "extracts|info|revisions",
        "explaintext": 1, "redirects": 1, "inprop": "url", "rvprop": "ids|timestamp",
        "format": "json",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=30) as r:
                return next(iter(json.load(r)["query"]["pages"].values()))
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            wait = 5 * (attempt + 1)
            print(f"   limite de requêtes atteinte, nouvel essai dans {wait}s...")
            time.sleep(wait)
    raise RuntimeError(f"Échec du téléchargement : {title}")


def format_text(title: str, extract: str) -> str:
    """Retire les sections inutiles ; un paragraphe par bloc séparé par une ligne vide."""
    out, skip_level = [f"= {title} ="], None
    for line in extract.splitlines():
        s = line.strip()
        if not s:
            continue
        m = re.match(r"^(=+)\s*(.+?)\s*=+$", s)
        if m:
            level, name = len(m.group(1)), m.group(2)
            if skip_level is not None and level > skip_level:
                continue  # sous-section d'une section ignorée
            skip_level = level if name.lower() in DROP_SECTIONS else None
            if skip_level is None:
                out.append(f"{m.group(1)} {name} {m.group(1)}")
            continue
        if skip_level is None:
            out.append(s)
    # retire les titres de section restés vides (suivis d'un titre de même niveau ou supérieur)
    def level(l: str) -> int:
        return len(l) - len(l.lstrip("=")) if l.startswith("=") else 0

    cleaned = []
    for i, l in enumerate(out):
        nxt = out[i + 1] if i + 1 < len(out) else None
        if i > 0 and level(l) and (nxt is None or 0 < level(nxt) <= level(l)):
            continue
        cleaned.append(l)
    return "\n\n".join(cleaned) + "\n"


def slug(title: str) -> str:
    """Nom de fichier ASCII (sans accents) pour éviter les soucis entre systèmes."""
    ascii_title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    s = re.sub(r"[^\w]+", "_", ascii_title.lower()).strip("_")
    return s[:50]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, title in enumerate(ARTICLES, start=1):
        print(f"[{i:02d}/{len(ARTICLES)}] {title}")
        page = fetch(title)
        if "missing" in page:
            print("   introuvable, ignoré")
            continue
        text = format_text(page["title"], page.get("extract", ""))
        fname = f"{i:02d}_{slug(page['title'])}.txt"
        (OUT_DIR / fname).write_text(text, encoding="utf-8")
        rev = page.get("revisions", [{}])[0]
        rows.append({
            "fichier": fname, "titre": page["title"], "url": page.get("fullurl", ""),
            "revision_id": rev.get("revid", ""), "revision_date": rev.get("timestamp", ""),
            "caracteres": len(text), "mots": len(text.split()),
            "date_telechargement": date.today().isoformat(),
        })
        print(f"   -> {fname} ({len(text):,} caractères)")
        time.sleep(2)  # politesse envers l'API

    with (ROOT / "data" / "sources.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"\n{len(rows)} documents enregistrés dans {OUT_DIR.relative_to(ROOT)} ; "
          f"sources dans data/sources.csv")


if __name__ == "__main__":
    main()
