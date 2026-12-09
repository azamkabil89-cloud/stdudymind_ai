# StudyMind AI — NotebookLM-inspired learning assistant

StudyMind AI is a Streamlit app inspired by Google NotebookLM. Upload your own learning materials, ask questions grounded in those sources, and generate study resources.

## Features

- Upload PDF, DOCX, TXT, Markdown, and CSV files
- Source-grounded chat with filename references
- TF-IDF retrieval to select relevant text chunks
- Gemini or Groq model provider
- Source summaries and study guides
- Flashcards, quizzes, mind-map Mermaid text, glossary, and podcast-style audio scripts
- Save notebooks locally as JSON
- Download generated materials as Markdown

> This is an independent learning project, not an official Google product and not a complete replica of NotebookLM. It currently creates an audio script, not an audio recording. Video generation, YouTube ingestion, Google Drive integration, collaboration, and production-grade vector search are not included.

## 1. Requirements

- Python 3.10 or newer
- A Gemini API key OR a Groq API key
- Internet connection for AI requests

## 2. Install on Windows

Open Command Prompt or the VS Code terminal inside this project folder:

```bash
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Run the app

```bash
streamlit run app.py
```

Your browser should open the local app. If it does not, open the local URL printed in the terminal (usually `http://localhost:8501`).

## 4. Get an API key

- Gemini: https://aistudio.google.com/app/apikey
- Groq: https://console.groq.com/keys

Paste the key into the sidebar of the app. Do not put real keys in Python files or GitHub.

## 5. Push the project to GitHub

Create a new empty repository on GitHub, then run these commands from the project folder:

```bash
git init
git add .
git commit -m "Initial StudyMind AI app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own GitHub repository URL.

## 6. Deploy on Streamlit Community Cloud

1. Push the project to GitHub.
2. Visit https://share.streamlit.io/
3. Sign in with GitHub.
4. Select **New app**.
5. Choose your repository, branch `main`, and main file `app.py`.
6. In **Advanced settings → Secrets**, add one or both keys:

```toml
GEMINI_API_KEY = "your-gemini-key"
GROQ_API_KEY = "your-groq-key"
```

7. Deploy.

The app currently asks for the API key in the sidebar. The secrets can be used in a future enhancement to preconfigure a private deployment.

## Project structure

```text
studymind_ai/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── .streamlit/
│   └── config.toml
└── src/
    ├── __init__.py
    ├── ai.py
    ├── ingest.py
    ├── retrieval.py
    └── workspace.py
```

## How it works

1. `ingest.py` extracts text from uploaded documents and splits it into overlapping chunks.
2. `retrieval.py` uses TF-IDF to select relevant chunks for the user's question.
3. `ai.py` sends the question and selected excerpts to Gemini or Groq.
4. `app.py` displays the chat and Studio outputs.
5. `workspace.py` saves extracted source text and notes to local JSON files.

## Important limitations

- Scanned PDFs may need OCR; this starter app extracts selectable PDF text.
- Retrieval is lightweight TF-IDF, not semantic embeddings.
- Source citations are filename references generated from retrieved excerpts, not guaranteed page-level citations.
- Uploaded content is sent to the selected AI provider when generating an answer.
- Local JSON saves are not a secure multi-user database. Do not use this starter version for confidential documents or public multi-user production use.

## Official learning resources

- NotebookLM: https://notebooklm.google.com/
- Streamlit docs: https://docs.streamlit.io/
- Gemini API docs: https://ai.google.dev/gemini-api/docs
- Groq docs: https://console.groq.com/docs
- GitHub Docs: https://docs.github.com/
