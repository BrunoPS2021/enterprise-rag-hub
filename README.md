# Enterprise RAG Hub

API de consulta corporativa construída com **FastAPI**, **LangChain**, **ChromaDB**, embeddings locais (`sentence-transformers/all-MiniLM-L6-v2`) e geração via API compatível com OpenAI na **Groq** (`openai/gpt-oss-120b`).

## Arquitetura e Diretrizes

- **Isolamento de contexto:** o prompt de sistema instrui o modelo a responder exclusivamente com base nos trechos recuperados e a recusar perguntas fora da base documental cadastrada.
- **Persistência local:** os embeddings e metadados ficam salvos localmente em `./chroma_db` (configurável via `CHROMA_PERSIST_DIR`).
- **Reindexação limpa:** o endpoint `POST /ingest` suporta `{"reset": true}` para recriar a coleção lógica no ChromaDB sem duplicar chunks e sem conflito de bloqueio de arquivos no Windows.
- **Filtro de relevância:** o `RAGEngine.ask()` aplica `max_distance` sobre o score retornado pelo ChromaDB para reduzir fontes irrelevantes.

## Configuração (`.env`)

Crie um arquivo `.env` na raiz do projeto com:

```env
GROQ_API_KEY=sua_chave_groq
GROQ_MODEL=openai/gpt-oss-120b
CHROMA_PERSIST_DIR=./chroma_db
DATA_DIR=./data
```

## Como Rodar e Testar

### Subir a API localmente

```powershell
uvicorn app.main:app --reload
```

### Rodar a suíte de testes

```powershell
python -m pytest -v
```

### Subir via Docker Compose

```powershell
docker compose up --build
```

### Subir via Docker Compose em background e rodar testes no container

```powershell
docker compose up --build -d
docker compose exec rag-hub python -m pytest -v
```