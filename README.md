# Enterprise Document Assistant

An agent-based Retrieval-Augmented Generation (RAG) app. Users upload PDF, TXT, CSV or Excel files and ask questions in plain English. Answers come from the uploaded documents, with citations.

## Setup (Windows)

1. Install Python 3.11 or 3.12.
2. In the project folder:

       python -m venv .venv
       .venv\Scripts\activate
       pip install -r requirements.txt

3. Copy `.env.example` to `.env` and fill in the values.

       OPENAI_API_KEY=
       OPENAI_LLM_MODEL=gpt-6-luna
       MAX_DISTANCE=0.8
       APP_PASSWORD=
       HF_TOKEN=

4. Run `streamlit run app.py`.
5. Run tests with `python -m pytest`.

## Architecture

    Upload -> Loaders -> Chunking -> Embeddings -> ChromaDB
    Question -> Planner -> Retriever -> Calculator -> Reasoner -> Validator -> Answer
                   ^                                               |
                   +---------------- one retry if weak ------------+

| Component | Technology |
|---|---|
| Interface | Streamlit |
| File reading | pypdf, pandas, openpyxl |
| Chunking | LangChain text splitter (800 characters, 120 overlap) |
| Embeddings | all-MiniLM-L6-v2 (runs locally) |
| Vector database | ChromaDB (cosine distance) |
| Agent workflow | LangGraph |
| LLM | OpenAI |

## Agent roles

| Agent | Role |
|---|---|
| Planner | Turns the question into 1 to 3 search queries; uses validator feedback on a retry |
| Retriever | Runs similarity search and removes duplicate and weak matches |
| Calculator | Chooses a sum, mean, min, max or count; pandas does the math |
| Reasoner | Writes an answer from the sources, with citations |
| Validator | Checks citations and whether the sources support the answer |

## Guardrails

- File type and 10 MB size limits
- Question length limits and blocking of some injection phrases
- Prompts tell the model to treat document text as data
- Citation number check and LLM validation
- Distance cut-off for weak matches
- 20 questions per session
- General error message to users, details in the log

## Deployment (Streamlit Community Cloud)

1. Push the project to a GitHub repository, without `.env`.
2. At share.streamlit.io, choose **Create app**, then select the repository, branch and `app.py`.
3. In **Advanced settings**, pick your Python version and add secrets:

       OPENAI_API_KEY = "your-key"
       LLM_MODEL = "gpt-6-luna"
       APP_PASSWORD = "choose-a-password"

4. Click **Deploy**.

## Limitations

- The vector database is shared by all users; files with the same name replace each other.
- Not suitable for confidential data: retrieved text is sent to OpenAI.
- Scanned PDFs are not read (no OCR).
- The calculator handles one operation and at most one filter.
- Phrase blocking can be bypassed, and validation can be wrong.
- The session question limit resets on refresh.
- Data stored on the cloud host may be lost when the app restarts.

## Challenges faced

Edit this list so it matches your own experience.

- `.env` did not exist by default and had to be created in the project root.
- Choosing a cost-effective model: the nano option was deprecated, so `gpt-6-luna` was used.
- The uploader showed a 200 MB limit; fixed with `.streamlit/config.toml`.
- Hugging Face showed an unauthenticated request warning while loading the embedding model.
- The calculator agent was not registered as a graph node (`add_edge` was used instead of `add_node`).