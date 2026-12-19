import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.rag import RAGEngine

TEST_QUERIES = [
    # Dentro do contexto (Nexus Corp Brasil)
    ("Qual o limite diário para alimentação em viagens nacionais?", True),
    ("Qual o prazo para envio de comprovante de reembolso?", True),
    ("Qual o SLA de resposta para incidente de Severidade 1?", True),
    ("É permitido colocar chaves de API ou CPF no repositório?", True),
    # Fora do contexto (deve recusar)
    ("Qual a receita líquida da empresa em 2024?", False),
    ("Quem é o presidente atual do Brasil?", False),
]

engine = RAGEngine()
for question, should_answer in TEST_QUERIES:
    docs_with_scores = engine.vectorstore.similarity_search_with_score(question, k=4)
    scores = [round(score, 3) for _, score in docs_with_scores]
    sources = list(dict.fromkeys(d.metadata.get("source", "?") for d, _ in docs_with_scores))
    print(f"[{'RESP' if should_answer else 'RECUSAR'}] {question}")
    print(f"  scores={scores} | sources={sources}\n")