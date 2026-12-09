import streamlit as st
from src.ingest import extract_upload, split_text
from src.retrieval import retrieve
from src.ai import generate
from src.workspace import save_workspace, load_workspace

st.set_page_config(page_title="StudyMind AI", page_icon="📚", layout="wide")
st.markdown("""
<style>
.stApp {background: #f7f8fc;}
.block-container {padding-top: 1.5rem; max-width: 1400px;}
.hero {padding: 1.2rem 1.4rem; border-radius: 18px; background: linear-gradient(120deg,#172554,#4338ca); color:white; margin-bottom:1rem;}
.hero h1 {color:white; margin:0;}
.small-muted {color:#64748b;font-size:.9rem;}
[data-testid="stSidebar"] {background:#eef2ff;}
</style>
""", unsafe_allow_html=True)

if "sources" not in st.session_state:
    st.session_state.sources = []
if "messages" not in st.session_state:
    st.session_state.messages = []
if "notes" not in st.session_state:
    st.session_state.notes = []
if "last_output" not in st.session_state:
    st.session_state.last_output = ""
if "last_output_title" not in st.session_state:
    st.session_state.last_output_title = ""
if "workspace_name" not in st.session_state:
    st.session_state.workspace_name = "My Study Notebook"

with st.sidebar:
    st.title("📚 StudyMind AI")
    st.caption("Your personal source-grounded learning workspace")
    st.session_state.workspace_name = st.text_input("Notebook name", st.session_state.workspace_name)
    st.divider()
    st.subheader("AI provider")
    provider = st.selectbox("Choose model provider", ["Gemini", "Groq"])
    if provider == "Gemini":
        api_key = st.text_input("Gemini API key", type="password", help="Get a key from Google AI Studio.")
        model = st.text_input("Gemini model", "gemini-2.5-flash")
    else:
        api_key = st.text_input("Groq API key", type="password", help="Get a key from Groq Console.")
        model = st.text_input("Groq model", "llama-3.3-70b-versatile")
    st.caption("Keys are used for your current session. Do not share them.")
    st.divider()
    uploaded = st.file_uploader(
        "Add sources",
        type=["pdf", "txt", "md", "docx", "csv"],
        accept_multiple_files=True,
        help="Add PDF, Word, text, Markdown, or CSV files."
    )
    if st.button("＋ Add uploaded sources", use_container_width=True, type="primary"):
        if not uploaded:
            st.warning("Choose one or more files first.")
        else:
            added = 0
            existing = {s["name"] for s in st.session_state.sources}
            for f in uploaded:
                if f.name in existing:
                    continue
                try:
                    text = extract_upload(f)
                    if not text.strip():
                        st.warning(f"No readable text found in {f.name}.")
                        continue
                    chunks = split_text(text)
                    st.session_state.sources.append({"name": f.name, "text": text, "chunks": chunks})
                    added += 1
                except Exception as exc:
                    st.error(f"Could not read {f.name}: {exc}")
            st.success(f"Added {added} source(s).")
    st.divider()
    st.subheader(f"Sources · {len(st.session_state.sources)}")
    if st.session_state.sources:
        for i, source in enumerate(st.session_state.sources):
            c1, c2 = st.columns([5, 1])
            c1.caption(f"📄 {source['name']}")
            if c2.button("✕", key=f"remove_{i}"):
                st.session_state.sources.pop(i)
                st.rerun()
    else:
        st.caption("Your uploaded documents will appear here.")
    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Save notebook", use_container_width=True):
            path = save_workspace(st.session_state.workspace_name, st.session_state.sources, st.session_state.notes)
            st.success(f"Saved: {path}")
    with c2:
        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    saved = load_workspace()
    if saved:
        selected = st.selectbox("Load saved notebook", ["Choose..."] + list(saved.keys()))
        if selected != "Choose..." and st.button("Load notebook"):
            data = saved[selected]
            st.session_state.workspace_name = data.get("name", selected)
            st.session_state.sources = data.get("sources", [])
            st.session_state.notes = data.get("notes", [])
            st.session_state.messages = []
            st.rerun()

st.markdown(f'<div class="hero"><h1>📚 {st.session_state.workspace_name}</h1><p>Understand your documents. Ask better questions. Learn faster.</p></div>', unsafe_allow_html=True)
tab_chat, tab_studio, tab_notes, tab_guide = st.tabs(["💬 Ask your sources", "✨ Studio", "📝 Notes", "ℹ️ Guide"])

def require_ready():
    if not st.session_state.sources:
        st.info("Add at least one source from the sidebar to get started.")
        return False
    if not api_key:
        st.warning(f"Enter your {provider} API key in the sidebar.")
        return False
    return True

with tab_chat:
    left, right = st.columns([3, 1])
    with right:
        st.metric("Sources", len(st.session_state.sources))
        st.metric("Text chunks", sum(len(s["chunks"]) for s in st.session_state.sources))
        st.caption("Answers are based on the sources selected below.")
    with left:
        if st.session_state.sources:
            source_names = [s["name"] for s in st.session_state.sources]
            selected_sources = st.multiselect("Use these sources", source_names, default=source_names)
        else:
            selected_sources = []
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        prompt = st.chat_input("Ask a question about your uploaded documents...")
        if prompt:
            if not require_ready():
                st.stop()
            chosen = [s for s in st.session_state.sources if s["name"] in selected_sources]
            context = retrieve(prompt, chosen, top_k=6)
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            with st.chat_message("assistant"):
                with st.spinner("Reading your sources..."):
                    answer = generate(provider, api_key, model, prompt, context, task="Answer the question using only the supplied source excerpts. If the answer is not in the excerpts, say so. Cite claims using [Source: filename].")
                st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})

with tab_studio:
    st.subheader("Create learning materials")
    st.write("Generate study resources directly from your uploaded documents.")
    task_labels = {
        "Source summary": "Create a clear structured summary of the sources. Include key ideas, definitions, and important details.",
        "Study guide": "Create a detailed study guide with headings, key concepts, simple explanations, and a short revision checklist.",
        "Flashcards": "Create 12 useful flashcards. Format each as **Q:** question then **A:** concise answer. Base them only on the sources.",
        "Quiz": "Create a 10-question multiple-choice quiz based only on the sources. Give four options per question, then provide an answer key with brief explanations at the end.",
        "Mind map": "Create a text mind map in Mermaid mindmap syntax. Include a central topic and meaningful branches based on the sources. Return only the Mermaid code block.",
        "Key terms": "Extract important terms and create a glossary with simple definitions based on the sources.",
        "Audio overview script": "Write a natural two-host podcast-style audio overview script discussing the most important ideas, examples, and connections in the sources. Label the hosts."
    }
    task_choice = st.selectbox("Choose a Studio tool", list(task_labels.keys()))
    extra = st.text_area("Optional instructions", placeholder="Example: Explain it for a beginner and use simple English.")
    if st.button("Generate " + task_choice, type="primary", disabled=not bool(st.session_state.sources)):
        if not require_ready():
            st.stop()
        all_context = retrieve("main ideas, concepts, definitions and important facts", st.session_state.sources, top_k=12)
        task_prompt = task_labels[task_choice] + ("\nAdditional instructions: " + extra if extra else "")
        with st.spinner(f"Creating {task_choice.lower()}..."):
            result = generate(provider, api_key, model, task_prompt, all_context,
                              task="You are a careful study assistant. Use only the provided source excerpts. Do not invent facts. Refer to source filenames where relevant.")
        st.session_state.last_output = result
        st.session_state.last_output_title = task_choice

    if st.session_state.last_output:
        st.divider()
        st.subheader(f"Latest output: {st.session_state.last_output_title}")
        st.markdown(st.session_state.last_output)
        st.download_button(
            "Download result (.md)",
            st.session_state.last_output,
            file_name=st.session_state.last_output_title.lower().replace(" ", "_") + ".md",
            mime="text/markdown",
        )
        if st.button("Save latest output as a note"):
            st.session_state.notes.append({
                "title": st.session_state.last_output_title,
                "content": st.session_state.last_output,
            })
            st.success("Saved to Notes.")

with tab_notes:
    st.subheader("Your saved notes")
    if not st.session_state.notes:
        st.info("Generated materials can be saved here.")
    for i, note in enumerate(st.session_state.notes):
        with st.expander(note["title"], expanded=(i == len(st.session_state.notes)-1)):
            st.markdown(note["content"])
            st.download_button("Download note", note["content"], file_name=f"note_{i+1}.md", key=f"note_dl_{i}")

with tab_guide:
    st.subheader("Quick start")
    st.markdown("""
    1. **Create a notebook:** Edit the notebook name in the sidebar.
    2. **Add sources:** Upload PDF, DOCX, TXT, Markdown, or CSV files.
    3. **Choose an AI provider:** Enter a Gemini or Groq API key in the sidebar.
    4. **Ask questions:** Open *Ask your sources* and ask questions about your documents.
    5. **Generate resources:** Open *Studio* to create summaries, study guides, flashcards, quizzes, mind maps, glossaries, or podcast scripts.
    6. **Save your work:** Use *Save notebook* in the sidebar. Saved notebooks are stored locally in the `data/` folder.

    **Important:** This starter project uses local TF-IDF retrieval. It is a lightweight retrieval method, not a full vector database. Answers can still be inaccurate, so verify important information against the original documents.

    **Privacy:** Your source text is sent to the AI provider you select when you ask a question or generate an output. Only upload material you are allowed to share with that provider.
    """)
    st.markdown("**Useful links**")
    st.markdown("- [NotebookLM](https://notebooklm.google.com/)\n- [Streamlit documentation](https://docs.streamlit.io/)\n- [Google AI Studio](https://aistudio.google.com/)\n- [Groq Console](https://console.groq.com/)")
