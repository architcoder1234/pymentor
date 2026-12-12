# PyMentor — Technical Interview Q&A

## Beginner
1. **Is PyMentor a generative LLM like ChatGPT?**  
   No. PyMentor is an offline, retrieval-based chatbot. It uses TF-IDF and cosine similarity to retrieve curated notes from `knowledge_base.json` (40 notes across 18 topics).
2. **What happens when a user asks an unrelated question like "What is quantum gravity?"**  
   Because the cosine similarity falls below `DEFAULT_THRESHOLD = 0.25`, PyMentor refuses to guess and offers clickable "Did you mean?" suggestions from the closest notes.
3. **Why does PyMentor use SQLite?**  
   To persist chat history, retrieval explanations, quiz attempts, Mistake Notebook entries, Daily Challenge completions, and Code Quest XP across browser refreshes.

## Intermediate
4. **How does `chatbot_engine.py` handle paraphrases and spelling mistakes?**  
   `text_preprocessing.py` maps common plurals and Python synonyms (`crash`/`bug` -> `error`, `iterate` -> `loop`), `TfidfVectorizer(ngram_range=(1, 2))` captures word pairs, and `_correct_typos()` uses `difflib.get_close_matches` against the known vocabulary.
5. **How does the Adaptive Quiz recommend weak topics?**  
   `recommend_weak_topics()` in `learning_engine.py` uses a transparent, rule-based formula (`wrong_rate * 2 + unresolved_mistakes`) over SQLite `quiz_attempts` and `mistakes`—no neural network is claimed.
6. **How does the Python Error Explainer work without running unsafe code?**  
   It matches pasted tracebacks against common Python exception patterns (`KeyError`, `TypeError`, etc.) and parses code snippets safely with `ast.parse()` to pinpoint `SyntaxError` / `IndentationError` line numbers.

## Difficult
7. **Why was arbitrary `subprocess` code execution disabled in `code_runner.py`?**  
   An AST import blacklist + local `subprocess` on Windows does not provide OS-level sandboxing (filesystem/network/memory isolation). Rather than claiming false security, execution is disabled (`EXECUTION_ENABLED = False`) and replaced with safe AST static analysis and deterministic output-prediction challenges.
8. **Why is cosine similarity not a probability of answer correctness?**  
   Cosine similarity only measures geometric overlap of TF-IDF token weights between the query and stored question+aliases; a high overlap doesn't guarantee semantic correctness, and vice versa.
