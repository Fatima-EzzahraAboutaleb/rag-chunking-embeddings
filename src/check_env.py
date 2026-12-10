"""Vérifie que l'environnement du TP-Projet RAG est prêt."""
import sys

print("Python :", sys.version.split()[0])

import torch
print("PyTorch :", torch.__version__, "| CUDA disponible :", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU :", torch.cuda.get_device_name(0))

import faiss, sentence_transformers, pypdf, nltk, pandas, matplotlib
print("faiss :", faiss.__version__)
print("sentence-transformers :", sentence_transformers.__version__)
print("pypdf :", pypdf.__version__)

nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)
print("Test phrases :", nltk.sent_tokenize("Bonjour. Ceci est un test.", language="french"))

from sentence_transformers import SentenceTransformer
m = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
print("MiniLM OK, dimension :", m.encode(["test"]).shape[1])
print("\nEnvironnement prêt !")
