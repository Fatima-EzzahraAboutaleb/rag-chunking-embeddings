# TP-Projet RAG : influence du chunking et des embeddings sur le Retrieval

 2026–2027.

**Problématique** : comment le choix de la technique de *chunking* et du modèle d'*embedding*
influence-t-il la pertinence des passages récupérés dans un système RAG ?

## Domaine du corpus : santé numérique
17 articles de Wikipédia (FR), au format TXT, dans `data/corpus/`.
Licence CC BY-SA 4.0. Les URL et révisions sont listées dans [`data/sources.csv`](data/sources.csv).

## Pipeline
1. Corpus : chargement et nettoyage (`src/loader.py`)
2. Chunking : 4 stratégies (caractères, mots, phrases, paragraphes) : `src/chunking.py`, analyse dans [`results/analyse_chunking.md`](results/analyse_chunking.md)
3. Embedding : 3 modèles (MiniLM, Multilingual-E5, BGE-M3) : `src/embeddings.py`, analyse dans [`results/analyse_embeddings.md`](results/analyse_embeddings.md)
4. Indexation FAISS (`IndexFlatIP`, vecteurs normalisés) : `src/indexing.py`, analyse dans [`results/analyse_faiss.md`](results/analyse_faiss.md)
5. Protocole : 20 questions de référence (`data/questions.json`), voir [`results/protocole.md`](results/protocole.md)
6. Évaluation (Precision@5, Recall@5, MRR, temps) : `src/evaluation.py`, analyse dans [`results/analyse_evaluation.md`](results/analyse_evaluation.md)
7. Analyse : tableaux 9.1 / 9.2 et figures (`src/analysis.py`), interprétation dans [`results/analyse_resultats.md`](results/analyse_resultats.md)
8. Génération de réponses avec un LLM local (Ollama, `qwen2.5:3b`, Top-3) : `src/generation.py`, analyse dans [`results/analyse_generation.md`](results/analyse_generation.md)

## Installation
```bash
conda create -n rag python=3.11 -y
conda activate rag
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt
python src/check_env.py
```

## Utilisation
```bash
python src/download_corpus.py   # télécharge le corpus (déjà inclus dans le dépôt)
python src/loader.py            # nettoie, inspecte, écrit data/corpus_clean.jsonl
python src/chunking.py          # 15 configurations de chunking : statistiques, exemples, figure
python src/embeddings.py        # 3 modèles x 15 configurations + similarité A/B/C (cache/emb/)
python src/questions.py         # valide les 20 questions de référence (data/questions.json)
python src/indexing.py          # 12 index FAISS (E01-E12) + démonstration Top-5
python src/indexing.py -q "Qu'est-ce que FHIR ?" -c P2 -m BGE-M3   # recherche libre
python src/evaluation.py        # Precision@5, Recall@5, MRR, temps : 15 configurations x 3 modèles
python src/analysis.py          # tableaux 9.1 / 9.2, figures, tableaux Markdown générés

# Exercice 8 : installer Ollama (https://ollama.com), puis
ollama pull qwen2.5:3b
python src/generation.py        # 20 questions x 3 modes (RAG E11, RAG E10, sans contexte)
python src/generation.py -q "Qu'est-ce que FHIR ?"   # question libre (RAG E11)
python src/generation.py --scores-only               # recalcule la synthèse sans régénérer
```

## Structure
```
data/corpus/       documents sources (TXT)
data/sources.csv   provenance du corpus
src/               code du pipeline
results/           tableaux, graphiques, captures d'écran
```
