# Python Q&A Chatbot (PyMentor)

I built this as an offline Python study helper so I could ask questions in plain English, review notes from class, and practice quizzes without needing an internet connection or an OpenAI API key. It does not use an LLM. Instead, it matches your question against 40 curated notes in `knowledge_base.json` using bigram TF-IDF and cosine similarity.

## What is inside

- Chat Tutor: asks Python questions, shows code examples, explains which TF-IDF terms matched, and offers clickable related follow-up questions. If similarity is below 0.25, it admits it doesn't know and suggests the closest notes.
- Learn Python: browse all 18 topics with a 3D hover-flip flashcard view and difficulty filters.
- Adaptive Quiz & Mistake Notebook: MCQs that log wrong answers to SQLite so I can retry them later, plus a weak-topic recommender and Plotly Progress Dashboard.
- Coding Challenges & Python Arcade: safe `ast.parse` syntax checking, 10-level Code Quest, and 6 leveled mini-games (Bug Hunt, Output Arcade, Code Scramble, 60s Syntax Blitz, Escape Room, and PyWordle).

![PyMentor Chat Tutor](reports/pymentor_ui.png)

![PyMentor Python Arcade](reports/pymentor_arcade.png)

## A couple of things that broke on the first try

1. Originally I tried running user code in a subprocess with an AST import blacklist, which turned out to be unsafe because Python tricks can bypass AST checks. I disabled arbitrary execution completely (`EXECUTION_ENABLED = False`) and switched the coding challenges to deterministic output prediction and `ast.parse` error checking.
2. In Streamlit, I accidentally put a Hint expander inside another Daily Challenge expander, which threw a `StreamlitAPIException` when opening that tab. Replacing the inner expander with a checkbox fixed it.

## How to run

```powershell
cd python_chatbot
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py --server.port 8501
```

Run tests:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s . -p "test_*.py" -v
```

## Author
**Archit Srivastava** · GitHub: [architcoder1234](https://github.com/architcoder1234)
