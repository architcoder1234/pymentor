# Technical Interview & Architecture Notes — Python Q&A Chatbot (PyMentor)

## What my project actually is
It's an offline Python Q&A and study app. When you type a question, it doesn't call GPT or any LLM—it uses `TfidfVectorizer` (1-2 word n-grams) and cosine similarity from `scikit-learn` to find the closest match out of 40 notes in `knowledge_base.json` (18 topics). If the best score is below `0.25`, it says it doesn't know and shows the top 3 closest questions as suggestions.

## Engineering trade-offs & interview notes
- **Why TF-IDF + cosine similarity instead of an LLM?** An LLM needs either a paid API key or a huge local model that's slow on a normal laptop. TF-IDF runs in milliseconds on CPU. The trade-off is it only matches words/bigrams and the synonyms I added in `text_preprocessing.py`, so completely different wording can still miss.
- **Is 0.25 a probability?** No, cosine similarity is just the angle/dot-product between normalized TF-IDF vectors. I picked 0.25 by trial and error—0.30 was rejecting too many valid paraphrases, though I'm not 100% sure 0.25 is optimal if I add 100 more notes later.
- **How does typo handling work?** `_correct_typos()` in `chatbot_engine.py` uses `difflib.get_close_matches` (cutoff 0.82) against words in the TF-IDF vocabulary when a word is 5+ letters long.
- **Why is code execution disabled?** Running arbitrary user code in a Python `subprocess` with an AST blacklist isn't a real OS sandbox, so I turned execution off (`EXECUTION_ENABLED = False` in `code_runner.py`). Instead, users check syntax with `ast.parse()` and play a 10-level output-prediction game (`coding_game.py`).
- **How does the Adaptive Quiz work?** Nothing fancy—`recommend_weak_topics()` just counts wrong quiz attempts and unresolved Mistake Notebook entries in SQLite (`wrong_rate * 2 + open_mistakes`).

## Current test status
- 27 unit & Streamlit `AppTest` checks pass (`python -m unittest discover -s . -p "test_*.py" -v`).
- All 9 Streamlit pages (including Chat Tutor follow-ups and 6 leveled Python Arcade games) render cleanly without exceptions.

## UI Screenshots

![PyMentor UI](reports/pymentor_ui.png)

![PyMentor Arcade](reports/pymentor_arcade.png)
