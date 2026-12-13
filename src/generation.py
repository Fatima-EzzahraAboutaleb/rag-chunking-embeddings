"""Exercice 8 : génération de réponses avec un LLM local (Ollama) à partir des chunks Top-3.

Usage :
    python src/generation.py                         # 20 questions x 3 modes, puis scores
    python src/generation.py -q "Qu'est-ce que FHIR ?"   # une question libre (mode RAG E11)
    python src/generation.py --llm llama3.2:3b       # autre modèle Ollama

Prérequis : Ollama lancé (http://localhost:11434) et le modèle téléchargé :
    ollama pull qwen2.5:3b

Modes comparés (même LLM, même prompt système, température 0) :
    rag_E11       Top-3 de la meilleure configuration (Paragraphes P2 + Multilingual-E5)
    rag_E10       Top-3 de la configuration la plus faible en paragraphes (P2 + MiniLM)
    sans_contexte le LLM seul, sans document  -> mesure ce que le LLM « invente »

Mesures automatiques (la correction et la fidélité sont jugées à la main, voir
data/jugement_generation.json et results/analyse_generation.md) :
    contexte_pertinent    au moins un des 3 chunks contient un passage de référence
    sources_citees        numéros [n] cités dans la réponse ; citation_valide = chacun dans 1..3
    citation_pertinente   part des chunks cités qui contiennent un passage de référence
    similarite_reference  cosinus (E5) entre la réponse et la réponse attendue
    support_lexical       part des mots pleins de la réponse présents dans le contexte
    nombres_hors_contexte nombres de la réponse absents du contexte (indice d'hallucination)
    nb_mots, temps_s, tokens_generes
"""
from __future__ import annotations

import argparse
import json
import re
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

from chunking import load_chunks
from embeddings import MODELS, encode_queries, unload_all
from evaluation import relevant_chunk_ids
from indexing import build_store, search
from questions import load_questions

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
JUDGE_FILE = ROOT / "data" / "jugement_generation.json"

OLLAMA_URL = "http://localhost:11434"
DEFAULT_LLM = "qwen2.5:3b"
TOP_K = 3
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 300}

MODES = {
    "rag_E11": ("P2", "E5"),
    "rag_E10": ("P2", "MiniLM"),
    "sans_contexte": None,
}

SYSTEM_RAG = (
    "Tu es un assistant qui répond à des questions sur la santé numérique.\n"
    "Règles :\n"
    "1. Réponds UNIQUEMENT à partir des extraits fournis, jamais avec tes connaissances.\n"
    "2. Après chaque information, indique l'extrait utilisé entre crochets, par exemple [1] ou [2].\n"
    "3. Si les extraits ne contiennent pas la réponse, réponds exactement : "
    "« Je ne trouve pas la réponse dans les documents fournis. »\n"
    "4. Réponds en français, en 1 à 4 phrases, sans introduction ni conclusion."
)
SYSTEM_SANS_CONTEXTE = (
    "Tu es un assistant qui répond à des questions sur la santé numérique.\n"
    "Réponds en français, en 1 à 4 phrases, sans introduction ni conclusion."
)
REFUS = "je ne trouve pas la réponse"


# =============================================================== prompt
def build_context(hits) -> str:
    blocs = []
    for n, h in enumerate(hits, start=1):
        c = h.chunk
        titre = c.source.removesuffix(".txt")
        section = " > ".join(c.sections)
        blocs.append(f"[{n}] Source : {titre} — section : {section}\n{c.text.strip()}")
    return "\n\n".join(blocs)


def build_messages(question: str, context: str | None) -> list[dict]:
    if context is None:
        return [{"role": "system", "content": SYSTEM_SANS_CONTEXTE},
                {"role": "user", "content": question}]
    user = f"Extraits :\n\n{context}\n\nQuestion : {question}\nRéponse :"
    return [{"role": "system", "content": SYSTEM_RAG}, {"role": "user", "content": user}]


# =============================================================== Ollama
def ollama(path: str, payload: dict | None = None, timeout: float = 300) -> dict:
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(OLLAMA_URL + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def check_ollama(llm: str) -> None:
    try:
        tags = ollama("/api/tags", timeout=5)
    except (urllib.error.URLError, ConnectionError) as e:
        raise SystemExit(f"Ollama ne répond pas sur {OLLAMA_URL} ({e}).\n"
                         "Lancez l'application Ollama (ou « ollama serve ») puis réessayez.")
    names = {m["name"] for m in tags.get("models", [])}
    if llm not in names and f"{llm}:latest" not in names:
        raise SystemExit(f"Modèle « {llm} » absent. Téléchargez-le : ollama pull {llm}\n"
                         f"Modèles disponibles : {sorted(names) or 'aucun'}")


def generate(llm: str, messages: list[dict]) -> dict:
    t0 = time.perf_counter()
    r = ollama("/api/chat", {"model": llm, "messages": messages, "stream": False,
                             "options": OPTIONS, "keep_alive": "10m"})
    return {"reponse": r["message"]["content"].strip(),
            "temps_s": round(time.perf_counter() - t0, 2),
            "tokens_prompt": r.get("prompt_eval_count"),
            "tokens_generes": r.get("eval_count")}


def unload_llm(llm: str) -> None:
    """Libère la mémoire GPU (4 Go) avant de recharger un modèle d'embedding."""
    try:
        ollama("/api/generate", {"model": llm, "keep_alive": 0}, timeout=30)
    except Exception:
        pass


# =============================================================== mesures automatiques
STOP = set("""le la les un une des du de d l au aux et ou en dans par pour sur avec sans
est sont été être a ont avoir qui que quoi dont où ce cet cette ces se sa son ses leur leurs
il elle ils elles on nous vous ne pas plus très aussi comme mais donc car si tout tous toute
toutes entre afin ainsi être peut permet notamment également lors depuis selon chez cela""".split())


CITE = r"\[[\d,\s]+\]"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(ch for ch in s if not unicodedata.combining(ch)).replace("’", "'")


def content_words(s: str) -> list[str]:
    s = re.sub(CITE, " ", norm(s))
    return [w for w in re.findall(r"[a-z0-9]+", s) if len(w) >= 3 and w not in STOP]


def numbers(s: str) -> set[str]:
    s = re.sub(CITE, " ", s)
    return {n.replace(" ", "") for n in re.findall(r"\d[\d ]*\d|\d", s)}


def cited(answer: str) -> list[int]:
    return sorted({int(n) for grp in re.findall(r"\[([\d,\s]+)\]", answer)
                   for n in re.findall(r"\d+", grp)})


def auto_scores(row: dict, context: str | None, hit_ids: list[str], relevant: set[str]) -> dict:
    ans = row["reponse"]
    out = {"nb_mots": len(ans.split()), "refus": norm(REFUS) in norm(ans)}
    if context is None:
        out.update(contexte_pertinent=None, sources_citees="", citation_valide=None,
                   citation_pertinente=None, support_lexical=None, nombres_hors_contexte=None)
        return out
    srcs = cited(ans)
    ctx_words, ctx_norm = set(content_words(context)), norm(context)
    words = content_words(ans)
    hors = sorted(n for n in numbers(ans) if n not in re.sub(r"(?<=\d) (?=\d)", "", ctx_norm))
    valid = [s for s in srcs if 1 <= s <= len(hit_ids)]
    out.update(
        contexte_pertinent=any(h in relevant for h in hit_ids),
        sources_citees=" ".join(map(str, srcs)),
        citation_valide=bool(srcs) and len(valid) == len(srcs),
        citation_pertinente=(round(sum(hit_ids[s - 1] in relevant for s in valid) / len(valid), 2)
                             if valid else None),
        support_lexical=round(sum(w in ctx_words for w in words) / len(words), 2) if words else None,
        nombres_hors_contexte=" ".join(hors),
    )
    return out


def similarity_to_reference(rows: list[dict], questions) -> None:
    """Cosinus E5 (préfixe query: des deux côtés, usage symétrique) réponse / réponse attendue."""
    ref = {q.id: q.reponse_attendue for q in questions}
    answers = [re.sub(r"\s*\[[\d,\s]+\]", "", r["reponse"]) for r in rows]
    a = encode_queries("E5", answers)
    b = encode_queries("E5", [ref[r["id"]] for r in rows])
    for r, s in zip(rows, (a * b).sum(axis=1)):
        r["similarite_reference"] = round(float(s), 3)


# =============================================================== protocole
def retrieve_all(questions, modes: dict) -> dict:
    """Recherche Top-3 pour chaque mode RAG (avant de charger le LLM : mémoire GPU limitée)."""
    out = {}
    for mode, spec in modes.items():
        if spec is None:
            continue
        cfg, model = spec
        store = build_store(model, cfg, save=False)
        chunks = load_chunks(cfg)
        hits, _ = search(store, [q.question for q in questions], TOP_K)
        for q, h in zip(questions, hits):
            rel = set().union(*relevant_chunk_ids(q, chunks).values())
            out[(mode, q.id)] = (h, rel)
    unload_all()
    return out


def run(llm: str) -> list[dict]:
    questions = load_questions()
    retrieved = retrieve_all(questions, MODES)
    check_ollama(llm)
    generate(llm, build_messages("Bonjour", None))          # chargement du modèle hors mesure

    rows = []
    for mode, spec in MODES.items():
        print(f"\n=== Mode {mode} ({llm}) ===")
        for q in questions:
            if spec is None:
                context, hit_ids, relevant, hits = None, [], set(), []
            else:
                hits, relevant = retrieved[(mode, q.id)]
                context = build_context(hits)
                hit_ids = [h.chunk.chunk_id for h in hits]
            row = {"mode": mode, "id": q.id, "categorie": q.categorie, "question": q.question,
                   "llm": llm, **generate(llm, build_messages(q.question, context))}
            row.update(auto_scores(row, context, hit_ids, relevant))
            row["chunks"] = [{"rang": h.rank, "score": round(h.score, 4), "source": h.chunk.source,
                              "sections": h.chunk.sections, "chunk_id": h.chunk.chunk_id,
                              "pertinent": h.chunk.chunk_id in relevant} for h in hits]
            rows.append(row)
            print(f"  {q.id} {row['temps_s']:5.1f}s  {row['reponse'][:110].replace(chr(10), ' ')}")
    unload_llm(llm)
    similarity_to_reference(rows, questions)
    return rows


# =============================================================== sorties
def write_outputs(rows: list[dict], questions) -> None:
    import pandas as pd

    RESULTS_DIR.mkdir(exist_ok=True)
    with open(RESULTS_DIR / "generation_reponses.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    df = pd.DataFrame([{k: v for k, v in r.items() if k != "chunks"} for r in rows])
    df.to_csv(RESULTS_DIR / "generation_reponses.csv", index=False, encoding="utf-8-sig")

    # fichier lisible : question, réponse attendue, sources récupérées, réponses des 3 modes
    ref = {q.id: q for q in questions}
    lines = ["# Réponses générées (Exercice 8)\n",
             f"LLM : `{rows[0]['llm']}` via Ollama, température 0, Top-{TOP_K}. "
             "✓ = chunk contenant un passage de référence. Fichier généré par "
             "`src/generation.py`.\n"]
    for qid in ref:
        q = ref[qid]
        lines.append(f"\n## {qid} ({q.categorie}) — {q.question}\n")
        lines.append(f"**Réponse attendue :** {q.reponse_attendue}\n")
        for r in (r for r in rows if r["id"] == qid):
            lines.append(f"\n**{r['mode']}** ({r['temps_s']} s, {r['nb_mots']} mots)")
            for c in r["chunks"]:
                mark = "✓" if c["pertinent"] else "✗"
                lines.append(f"- [{c['rang']}] {mark} {c['source']} § {' > '.join(c['sections'])}")
            lines.append("\n> " + r["reponse"].replace("\n", "\n> ") + "\n")
    (RESULTS_DIR / "generation_exemples.md").write_text("\n".join(lines), encoding="utf-8")


def summary(rows: list[dict]) -> "pd.DataFrame":
    import pandas as pd

    df = pd.DataFrame([{k: v for k, v in r.items() if k != "chunks"} for r in rows])
    agg = df.groupby("mode", sort=False).agg(
        contexte_pertinent=("contexte_pertinent", "mean"),
        citation_valide=("citation_valide", "mean"),
        citation_pertinente=("citation_pertinente", "mean"),
        refus=("refus", "mean"),
        support_lexical=("support_lexical", "mean"),
        nb_nombres_hors_ctx=("nombres_hors_contexte",
                             lambda s: int((s.fillna("").str.len() > 0).sum()) if s.notna().any() else None),
        similarite_ref=("similarite_reference", "mean"),
        mots=("nb_mots", "mean"),
        temps_s=("temps_s", "mean"),
    )
    if JUDGE_FILE.exists():                      # jugement manuel, s'il a été rempli
        judge = json.loads(JUDGE_FILE.read_text(encoding="utf-8"))["jugements"]
        j = pd.DataFrame([{"mode": m, "id": qid, **v} for m, d in judge.items()
                          for qid, v in d.items()])
        j = df[["mode", "id"]].merge(j, on=["mode", "id"], how="left")
        jm = j.groupby("mode", sort=False)[["correct", "fidele", "hallucination", "concis"]].mean()
        agg = agg.join(jm)
    return agg.round(3)


def main() -> None:
    import pandas as pd

    parser = argparse.ArgumentParser()
    parser.add_argument("-q", "--question")
    parser.add_argument("--llm", default=DEFAULT_LLM)
    parser.add_argument("--scores-only", action="store_true",
                        help="recalcule le tableau à partir de generation_reponses.jsonl")
    args = parser.parse_args()
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 20)

    if args.question:                            # question libre, mode RAG E11
        cfg, model = MODES["rag_E11"]
        hits, _ = search(build_store(model, cfg, save=False), [args.question], TOP_K)
        unload_all()
        check_ollama(args.llm)
        context = build_context(hits[0])
        print(f"--- Contexte (Top-{TOP_K}, {cfg} + {model}) ---\n{context}\n")
        res = generate(args.llm, build_messages(args.question, context))
        print(f"--- Réponse ({args.llm}, {res['temps_s']} s) ---\n{res['reponse']}")
        return

    questions = load_questions()
    if args.scores_only:
        texts = {c.chunk_id: c.text for c in load_chunks("P2")}
        CHUNK_TEXT = texts.__getitem__
        rows = [json.loads(l) for l in
                (RESULTS_DIR / "generation_reponses.jsonl").read_text(encoding="utf-8").splitlines()]
        for r in rows:                           # mesures recalculées (sans régénérer)
            hit_ids = [c["chunk_id"] for c in r["chunks"]]
            relevant = {c["chunk_id"] for c in r["chunks"] if c["pertinent"]}
            context = "\n\n".join(f"[{c['rang']}] {CHUNK_TEXT(c['chunk_id'])}"
                                   for c in r["chunks"]) if r["chunks"] else None
            r.update(auto_scores(r, context, hit_ids, relevant))
        write_outputs(rows, questions)
    else:
        rows = run(args.llm)
        write_outputs(rows, questions)
    agg = summary(rows)
    print("\n=== Synthèse par mode (moyennes sur 20 questions) ===")
    print(agg.T.to_string())
    agg.to_csv(RESULTS_DIR / "generation_synthese.csv", encoding="utf-8-sig")
    print("\nFichiers : results/generation_reponses.csv / .jsonl, results/generation_exemples.md, "
          "results/generation_synthese.csv")


if __name__ == "__main__":
    main()
