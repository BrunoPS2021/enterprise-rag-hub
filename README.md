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

## Ingestão Multi-Formato e Módulos Visuais

- **Formatos suportados no `/ingest`:** `.md`, `.txt`, `.json`, `.docx`, `.pdf`, `.csv`, `.xlsx` e imagens (`.png`, `.jpg`, `.jpeg`).
- **Observabilidade e erros:** middleware com `X-Request-ID` e `X-Response-Time-Ms`, endpoint `GET /metrics` e tratamentos explícitos `502` (falha no provedor LLM) e `504` (timeout).
- **Endpoints visuais (`/visual`):**
  - `POST /visual/chart`: gera gráfico `.png` com estilo customizado (tipo `bar`/`barh`/`line`/`pie`, cores, fonte, tamanho e rótulos).
  - `POST /visual/chart/from-prompt`: gera gráfico a partir de dados enviados ou com fallback padrão quando omitidos.
  - `POST /visual/logo`: gera um emblema/logo base em `.png` com nome da marca, conceito e cores.

## Como Rodar e Testar

```powershell
# Subir a API localmente
uvicorn app.main:app --reload

# Rodar a suíte de testes
python -m pytest -v

# Subir via Docker Compose
docker compose up --build
```