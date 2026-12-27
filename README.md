# KalaamGPT

**A domain-specific, retrieval-augmented conversational AI inspired by Dr. A.P.J. Abdul Kalam.**

KalaamGPT is a Flask application that retrieves passages from a local collection of Dr. Kalam's books and speeches before asking a hosted language model to answer. Its purpose is to make those writings searchable through a conversational interface—not to present a generic chatbot or to impersonate Dr. Kalam.

## Contents

- [Project highlights](#project-highlights)
- [Screenshots](#screenshots)
- [Architecture](#architecture)
- [RAG pipeline](#rag-pipeline)
- [Technology stack](#technology-stack)
- [Repository layout](#repository-layout)
- [Prerequisites](#prerequisites)
- [Install and configure](#install-and-configure)
- [Prepare and ingest the knowledge base](#prepare-and-ingest-the-knowledge-base)
- [Run locally](#run-locally)
- [Routes and API](#routes-and-api)
- [Authentication and conversation management](#authentication-and-conversation-management)
- [Talking avatar and voice](#talking-avatar-and-voice)
- [Tests](#tests)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Acknowledgements](#acknowledgements)
- [License](#license)
- [Folder documentation](#folder-documentation)

## Project highlights

- **A specific corpus:** responses are grounded in the local combined text at `knowledge_base/kalam_data.txt`, assembled from book PDFs and speech transcripts.
- **Local semantic retrieval:** FastEmbed creates query and document embeddings; ChromaDB stores the persistent vector collection.
- **Hosted response generation:** retrieved passages are included in prompts sent to the Groq API. The configured default model is `openai/gpt-oss-20b`.
- **Account-based chat:** users can sign up and log in, then create, search, rename, revisit, and delete their own saved conversations.
- **Two interaction modes:** a text-first conversation page and a separate avatar page supporting typed messages and browser speech features.
- **Inspectable ingestion scripts:** PDF conversion, transcript appending, and vector indexing are separate commands.

Retrieved passages are supplied as context, but the current response API does not return source citations or passage metadata. A RAG response is not a guarantee of factual accuracy.


## Application Screenshot

### 1. Home Page
![KalaamGPT Home Page](screenshots/home.png)

## Architecture

```mermaid
flowchart TD
    subgraph Preparation["Knowledge-base preparation"]
        PDF["PDFs in raw_data/"] --> PDFTool["convertPDF.py"]
        Speech["Transcripts in raw_speeches/"] --> SpeechTool["add_speeches.py"]
        PDFTool --> Text["knowledge_base/kalam_data.txt"]
        SpeechTool --> Text
        Text --> Ingest["ingest.py"]
        Ingest --> EmbedDocs["FastEmbed document embeddings"]
        EmbedDocs --> Chroma["Persistent ChromaDB collection"]
    end

    subgraph Request["Application request"]
        Browser["Browser UI"] --> Flask["Flask routes in app.py"]
        Flask --> RAG["rag_pipeline.py"]
        RAG --> EmbedQuery["FastEmbed query embedding"]
        EmbedQuery --> Chroma
        Chroma --> Retrieved["Top 3 retrieved text chunks"]
        Retrieved --> Prompt["Prompt with retrieved context"]
        Prompt --> Groq["Groq chat-completions API"]
        Groq --> Flask
        Flask --> Browser
        Flask <--> SQLite["SQLite users, conversations, and messages"]
    end

    Browser --> Voice["Browser Web Speech APIs for avatar voice"]
    Voice --> Browser
```

The local vector store and SQLite database are separate: ChromaDB contains knowledge chunks and embeddings; SQLite contains application accounts and conversation records.

## RAG pipeline

1. **Document ingestion:** `convertPDF.py` extracts Markdown-like text from `.pdf` files in `raw_data/`; `add_speeches.py` appends `.txt` transcripts from `raw_speeches/`. Both write to `knowledge_base/kalam_data.txt`.
2. **Preprocessing and chunking:** `ingest.py` splits the combined text on whitespace into 300-word chunks with 50-word overlap. It does not perform advanced semantic chunking or attach source metadata to the chunks.
3. **Embedding generation:** FastEmbed uses `sentence-transformers/all-MiniLM-L6-v2` for both ingestion-time and question embeddings.
4. **Vector storage:** ingestion recreates the `kalam_knowledge` collection in `./chroma_db`, configured for cosine distance, and adds chunk text with generated embeddings.
5. **Semantic retrieval:** each request embeds the question and asks ChromaDB for the three nearest documents.
6. **Context construction:** retrieved documents are joined with separators and inserted into a prompt that asks the model to stay grounded and acknowledge when the context does not support an answer.
7. **Response generation:** the prompt is sent to Groq's chat-completions API with `GROQ_MODEL` or the default `openai/gpt-oss-20b`. The resulting assistant text is returned to the browser and, when applicable, saved to the user's conversation.

The standard chat sends the current question and retrieved context, not prior turns, to the generation function. Avatar chat additionally passes up to the last 12 stored messages as conversation history.

## Technology stack

| Area | Implementation |
|---|---|
| Web application | Python, Flask |
| Authentication | Flask session cookies; Werkzeug password hashing |
| Application persistence | SQLite (`kalamgpt.db` by default) |
| Retrieval store | ChromaDB persistent client; `kalam_knowledge` collection |
| Embeddings | FastEmbed with `sentence-transformers/all-MiniLM-L6-v2` |
| Language model API | Groq chat completions; default model `openai/gpt-oss-20b` |
| PDF text extraction | PyMuPDF4LLM |
| Browser interface | HTML, CSS, and vanilla JavaScript |
| Browser voice | Web Speech API speech recognition and `SpeechSynthesis` |
| Python dependencies | See [`requirements.txt`](requirements.txt) |

## Repository layout

```text
.
├── app.py
├── rag_pipeline.py
├── convertPDF.py
├── add_speeches.py
├── ingest.py
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
├── knowledge_base/
│   ├── README.md
│   └── kalam_data.txt
├── raw_data/                 # Local PDF input directory; ignored by Git
│   └── README.md
├── raw_speeches/
│   ├── README.md
│   └── *.txt
├── scratch/
│   ├── README.md
│   ├── test_auth_flow.py
│   └── test_rag_chat.py
├── services/
│   ├── README.md
│   ├── __init__.py
│   ├── did_avatar.py
│   ├── speech_to_text.py
│   └── text_to_speech.py
├── scripts/
│   ├── evaluate_rag.py
│   ├── knowledge_word_count.py
│   └── latency_benchmark.py
├── evaluation/
│   ├── rag_dataset.json
│   ├── rag_evaluation.json
│   ├── knowledge_word_count.json
│   ├── latency_results.csv
│   └── pytest_report.xml
├── static/
│   ├── README.md
│   ├── avatar.css
│   ├── avatar.js
│   ├── landing.js
│   ├── script.js
│   ├── style.css
│   └── images/
│       └── README.md
├── templates/
│   ├── README.md
│   ├── avatar.html
│   ├── index.html
│   ├── landing.html
│   ├── login.html
│   └── signup.html
└── tests/
    ├── README.md
    ├── conftest.py
    ├── test_auth.py
    ├── test_conversations.py
    ├── test_rag.py
    ├── test_rag_pipeline.py
    └── test_did_avatar.py
```

`chroma_db/`, `kalamgpt.db`, `.env`, Python environments, and caches are runtime or local files and are not part of this source tree. The `raw_data/` directory is ignored by `.gitignore`; its PDFs must be supplied locally.

## Prerequisites

- Python 3.10 or later (the source uses modern union type syntax).
- A Groq API key with access to the selected model.
- Internet access for Groq requests and initial embedding-model retrieval if the model is not already cached.
- Optional: local PDF inputs if regenerating the text corpus.
- A modern browser for the web interface. Microphone and speech features depend on browser support and permission.

## Install and configure

From the repository root:

```bash
git clone https://github.com/asfahana01/KalaamGPT--.git
cd KalaamGPT--
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS or Linux
source .venv/bin/activate
```

Install the declared dependencies and create a local environment file:

```bash
python -m pip install -r requirements.txt
```

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

```bash
# macOS or Linux
cp .env.example .env
```

Set a real Groq key and replace the development Flask secret in `.env` before running the application. Do not commit `.env` or paste credentials into issues or logs.

### Environment variables

| Variable | Required | Default / purpose |
|---|---|---|
| `GROQ_API_KEY` | Yes | Groq credential used by `rag_pipeline.py`; import fails if unset. |
| `GROQ_MODEL` | No | Groq model identifier; defaults to `openai/gpt-oss-20b`. Not currently listed in `.env.example`. |
| `FLASK_SECRET_KEY` | For deployment; strongly recommended locally | Flask session signing key. The code falls back to `dev-secret-key-change-me`; replace it with a strong random value. |
| `DATABASE_URL` | No | Selects the SQLite file location; defaults to `sqlite:///kalamgpt.db`. This project uses SQLite, not a general database URL adapter. |

`services/did_avatar.py` accepts a provider API key as a function argument, but is not called by the Flask app and has no corresponding application environment variable.

## Prepare and ingest the knowledge base

The repository includes a combined text file at `knowledge_base/kalam_data.txt` and 33 transcript files in `raw_speeches/`. The `raw_data/` directory is excluded from Git, so the PDF files visible in a development checkout are not guaranteed to be present in a fresh clone.

To rebuild the combined corpus from PDFs and transcripts:

1. Place licensed/authorized PDF inputs in `raw_data/`.
2. Run PDF conversion, then append the transcripts:

   ```bash
   python convertPDF.py
   python add_speeches.py
   ```

3. Build or rebuild the persistent vector collection:

   ```bash
   python ingest.py
   ```

Important behavior before running these commands:

- `convertPDF.py` **overwrites** `knowledge_base/kalam_data.txt` using PDFs in `raw_data/`.
- `add_speeches.py` **appends** transcript content. Running it repeatedly appends duplicate speech text.
- `ingest.py` deletes and recreates the `kalam_knowledge` collection. Existing indexed data in that collection is replaced.
- Run all commands from the repository root; the scripts use relative paths.
- Verify that the combined file is non-empty and that ingestion completes before starting the app. The runtime pipeline expects the ChromaDB collection to exist.

To build from transcripts without PDFs, use a clean copy of the corpus or otherwise ensure the desired text is in `knowledge_base/kalam_data.txt`, then run `python ingest.py`. The ingestion script reads that combined file directly.

## Run locally

After configuration and confirming that `chroma_db/` contains the `kalam_knowledge` collection:

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000). The script starts Flask's built-in development server with debug mode enabled; this command is for local development, not production deployment.

## Routes and API

| Method | Path | Purpose | Access |
|---|---|---|---|
| `GET` | `/` | Landing page | Public |
| `GET` | `/login` | Login page | Public |
| `GET` | `/signup` | Sign-up page | Public |
| `POST` | `/logout` | Clear the browser session and redirect to login | Session |
| `GET` | `/chat` | Conversation interface | Signed in |
| `GET` | `/avatar` | Avatar interface | Signed in |
| `POST` | `/api/auth/signup` | Create an account | Public |
| `POST` | `/api/auth/login` | Validate credentials and create a session | Public |
| `POST` | `/api/auth/logout` | Clear the session | Signed in |
| `GET` | `/api/auth/me` | Return the current user | Signed in |
| `GET`, `POST` | `/api/conversations` | List or create the current user's conversations | Signed in |
| `GET`, `PUT`, `DELETE` | `/api/conversations/<conversation_id>` | Read, rename, or delete an owned conversation | Signed in |
| `GET` | `/api/conversations/<conversation_id>/messages` | List messages in an owned conversation | Signed in |
| `POST` | `/chat` | Retrieve context, generate an answer, and persist the exchange | Signed in |
| `POST` | `/chat` | Accept `multipart/form-data` with `message`, optional `conversation_id`, and `image` for image chat | Signed in |
| `POST` | `/api/classify-image` | Validate and classify an uploaded image with the optional CNN model | Signed in |
| `POST` | `/api/avatar/chat` | Generate an avatar response with recent conversation history | Signed in |
| `GET` | `/api/health` | Return `{"status":"ok"}` | Public |

The JSON endpoints use the Flask session cookie for authentication. API requests to protected endpoints without a session return an authentication error; protected page routes redirect to `/login`.

## Authentication and conversation management

Sign-up validates the supplied name, email, password confirmation, and minimum eight-character password, then stores a Werkzeug password hash. It does not automatically log the user in, verify the email, or implement an OTP flow. Login sets the user ID in the Flask session. The database is initialized on app startup and stores user accounts, conversations, and messages in SQLite.

Conversation queries are scoped to the signed-in user. Messages are persisted in user/assistant roles; deleting a conversation cascades to its messages. The regular chat UI supports creating, listing, searching, renaming, and deleting conversations. This is a basic application implementation: use a strong `FLASK_SECRET_KEY` and review deployment/security requirements before exposing it publicly.

## Talking avatar and voice

The `/avatar` page sends typed messages or browser-recognized speech to `/api/avatar/chat`. The backend uses the same retrieval store and Groq response generation as chat, adding up to the latest 12 stored messages as prompt history. The browser then reads the returned text using its `SpeechSynthesis` API. Voice availability, selected voice, microphone support, and permission are browser/device dependent; speech recognition is configured for `en-IN`.

The visual avatar is a still image plus a looping prerecorded video. The video is muted and is **not synchronized** to the generated speech; it is an AI-generated representation, not Dr. Kalam or an authentic recording. The regular chat page has a separate microphone input using the browser SpeechRecognition API.

The `services/did_avatar.py` module contains a D-ID API client, but the Flask route and browser avatar do not call it. Likewise, the speech sanitization and speech-text cleanup helpers in `services/` are not currently connected to the active chat flow. Do not treat these helpers as an enabled live-avatar or provider-backed feature.

## Image and CNN status

The current checkout has no image-upload UI, image API, CNN service/model/training script, dataset, or vision-provider integration. The composer supports text and browser speech only; CNN and image chat are deferred and are not part of this test scope.

## Tests

Run the pytest suite and generate a test report:

```bash
python -m pytest tests -q --junitxml=evaluation/pytest_report.xml
```

Latest run: **28 passed, 0 failed, 0 skipped**. Authentication, conversation, and route tests use temporary SQLite databases. Isolated RAG unit tests substitute dependency fakes; their results are not used as retrieval or latency metrics. One live `ask_kalam` request and 20 live benchmark requests were also run separately. The test report is saved at [`evaluation/pytest_report.xml`](evaluation/pytest_report.xml).

Additional evaluation commands:

```bash
python scripts/knowledge_word_count.py
python scripts/evaluate_rag.py
python scripts/latency_benchmark.py
```

Latest corpus verification: **271,360 whitespace-delimited tokens** in the only file directly read by ingestion, `knowledge_base/kalam_data.txt` (1,675,867 characters). The input is split with `str.split()` and chunked into 300-word windows with 50-word overlap; this produces **325,610 chunk tokens**, including **54,250 repeated overlap tokens**. All 1,086 generated chunks exactly match the `kalam_knowledge` ChromaDB collection; it contains no empty or exact-duplicate documents. The prior 1.6-million-word claim is not supported.

The actual 5-question exact-passage retrieval evaluation measured **Precision@3 0.000, Recall@3 0.000, MRR 0.000**. Relevance means the returned chunk ID contains one of the dataset's listed expected passages; this is a strict, small evaluation set, not a general semantic-accuracy claim. Full top-3 chunks and labels are in [`evaluation/rag_evaluation.json`](evaluation/rag_evaluation.json).

The actual 20-query live latency run measured (ms, average / median / min / max): local query embedding **14.07 / 14.58 / 7.65 / 22.61**; local Chroma retrieval **6.24 / 4.46 / 2.72 / 40.42**; external Groq generation **14,563.99 / 17,183.28 / 907.73 / 20,689.22**; combined end-to-end **14,584.32 / 17,200.79 / 919.23 / 20,704.63**. Individual measurements and summary rows are in [`evaluation/latency_results.csv`](evaluation/latency_results.csv).

Windows Code Integrity events 3033 and 3077 identified the exact prior FastEmbed failure: `py_rust_stemmers.cp312-win_amd64.pyd`, imported through FastEmbed's sparse BM25 module, was denied because it did not meet the enterprise signing-level requirements. The failure is not reproducible in the current system or project-venv Python: FastEmbed initializes and returns 384-dimensional embeddings in both. No policy was disabled or bypassed. If it recurs, use an IT-approved Python runtime/package build or have the endpoint administrator review the denied extension; do not weaken Application Control.

## Troubleshooting

| Symptom | Check |
|---|---|
| `GROQ_API_KEY not found` during startup/import | Set `GROQ_API_KEY` in the root `.env`; `.env.example` contains only a placeholder. |
| ChromaDB reports the collection is missing | Run `python ingest.py` from the repository root after confirming `knowledge_base/kalam_data.txt` has content. |
| Ingestion says the knowledge base is empty | Check the combined text file. `convertPDF.py` expects lowercase `.pdf` names in `raw_data/`; transcript ingestion expects `.txt` files in `raw_speeches/`. |
| Speeches appear multiple times in the combined corpus | `add_speeches.py` appends. Rebuild the corpus from a clean source before appending again. |
| New ingested content seems absent or old content vanished | Each `ingest.py` run recreates the collection; rebuild the desired combined text before indexing. |
| Avatar microphone or voice is unavailable | Check browser support and microphone permission, and try a browser that implements the Web Speech APIs. Typed input remains available on the avatar page. |
| Avatar video does not play | The page falls back to the portrait while browser speech may continue; verify local availability of `static/images/avatar_video.mp4`. |
| Login/session behavior fails after configuration changes | Check that `FLASK_SECRET_KEY` is stable between requests and that the browser accepts the session cookie. |

## Roadmap

These are possible future improvements, not features currently implemented:

- Return retrieved source labels and citations with each answer.
- Add repeatable retrieval/answer evaluation and corpus-quality checks.
- Add deployment-specific configuration, secure-cookie handling, and production guidance.
- Integrate or remove the currently standalone avatar service helpers based on product direction.
- Document corpus provenance and permissions for each source.

## Acknowledgements

KalaamGPT is inspired by the public life, writings, scientific work, and educational vision of Dr. A.P.J. Abdul Kalam. The project uses open-source Python libraries listed in [`requirements.txt`](requirements.txt), along with Groq's hosted API and browser-provided speech features. Users supplying book PDFs or transcripts are responsible for ensuring they have the rights to process and distribute those materials.

## License

The project is distributed under the [MIT License](LICENSE). That software license does not establish licensing or redistribution rights for third-party books, transcripts, photographs, or other media in the corpus/assets.

## Folder documentation

Each project directory has its own guide:

- [`knowledge_base/README.md`](knowledge_base/README.md)
- [`raw_data/README.md`](raw_data/README.md)
- [`raw_speeches/README.md`](raw_speeches/README.md)
- [`scratch/README.md`](scratch/README.md)
- [`services/README.md`](services/README.md)
- [`static/README.md`](static/README.md)
- [`static/images/README.md`](static/images/README.md)
- [`templates/README.md`](templates/README.md)
- [`tests/README.md`](tests/README.md)
