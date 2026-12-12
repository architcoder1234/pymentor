# PyMentor — Technical Explanation & Contributions

## Architecture & Modules
- `knowledge_base.json`: 40 curated Python notes across 18 topics (beginner, intermediate, advanced).
- `text_preprocessing.py` & `chatbot_engine.py`: Domain synonym normalization, `difflib` typo tolerance, bigram TF-IDF (`ngram_range=(1, 2)`), cosine similarity (`threshold=0.25`), and top-3 match explanations.
- `learning_engine.py`: 14-step Learning Roadmap with prerequisites, rule-based Adaptive Quiz recommender, safe `ast.parse` Error Explainer, and Daily Coding Challenges.
- `code_runner.py` & `coding_game.py`: Safe AST syntax/structure analyzer (`EXECUTION_ENABLED = False`) and 10-level deterministic output-prediction game.
- `chat_storage.py` & `app.py`: SQLite persistence (chat, mistakes, quiz attempts, challenges, game XP) and 8-section Streamlit workspace.
