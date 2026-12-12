"""TF-IDF retrieval over the local Python Q&A JSON file."""

from difflib import get_close_matches
import json
import re
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from text_preprocessing import preprocess_for_matching, preprocess_text


DEFAULT_THRESHOLD = 0.25
DEFAULT_KNOWLEDGE_PATH = Path(__file__).with_name("knowledge_base.json")


def load_knowledge_base(path: str | Path = DEFAULT_KNOWLEDGE_PATH) -> list[dict[str, Any]]:
    """Load and validate entries from a UTF-8 JSON knowledge base."""
    knowledge_path = Path(path)
    try:
        with knowledge_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except OSError as error:
        raise ValueError(f"Could not read knowledge base: {knowledge_path}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Knowledge base is not valid JSON: {knowledge_path}") from error

    entries = data.get("entries") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not entries:
        raise ValueError("Knowledge base must contain a non-empty 'entries' list.")

    required = {"id", "topic", "difficulty", "question", "answer"}
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict) or not required.issubset(entry):
            raise ValueError(f"Knowledge base entry {index + 1} is missing required fields.")
        if not all(isinstance(entry[field], str) and entry[field].strip() for field in required):
            raise ValueError(f"Knowledge base entry {index + 1} has an empty or invalid required field.")

    return entries


class PythonQABot:
    """Find the closest stored question and return its educational answer."""

    def __init__(
        self,
        entries: list[dict[str, Any]] | None = None,
        threshold: float = DEFAULT_THRESHOLD,
    ) -> None:
        if not 0.0 <= threshold <= 1.0:
            raise ValueError("threshold must be between 0 and 1.")

        self.entries = entries if entries is not None else load_knowledge_base()
        if not self.entries:
            raise ValueError("At least one knowledge base entry is required.")
        self.threshold = threshold
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            preprocessor=preprocess_for_matching,
            token_pattern=r"(?u)\b\w+\b",
            ngram_range=(1, 2),
        )
        # Treat an entry's alternate phrasings as additional searchable text.
        self.question_vectors = self.vectorizer.fit_transform(
            [" ".join([entry["question"], *entry.get("aliases", [])]) for entry in self.entries]
        )
        self._vocab_words = [
            term for term in self.vectorizer.get_feature_names_out()
            if " " not in term and len(term) >= 4
        ]

    def _correct_typos(self, text: str) -> str:
        corrected = []
        for token in preprocess_for_matching(text).split():
            if len(token) >= 5 and token not in self._vocab_words:
                close = get_close_matches(token, self._vocab_words, n=1, cutoff=0.82)
                corrected.append(close[0] if close else token)
            else:
                corrected.append(token)
        return " ".join(corrected)

    def _explain_match(self, query_vector, scores, top_k: int = 3) -> tuple[list[dict[str, Any]], list[str]]:
        ranked_indices = scores.argsort()[::-1][:top_k]
        top_matches = [
            {
                "question": self.entries[idx]["question"],
                "topic": self.entries[idx]["topic"],
                "score": float(scores[idx]),
            }
            for idx in ranked_indices
            if float(scores[idx]) > 0.0
        ]
        best_idx = int(ranked_indices[0])
        feature_names = self.vectorizer.get_feature_names_out()
        overlap = query_vector.multiply(self.question_vectors[best_idx]).toarray()[0]
        matched_indices = overlap.argsort()[::-1]
        matched_terms = [
            str(feature_names[idx])
            for idx in matched_indices
            if overlap[idx] > 0.0
        ][:6]
        return top_matches, matched_terms

    def answer(self, user_question: str) -> dict[str, Any]:
        """Return the answer, match metadata, score, and explanation for a user question."""
        if not isinstance(user_question, str):
            raise TypeError("user_question must be a string.")
        if not user_question.strip():
            return {
                "answer": "Please enter a question about Python.",
                "matched_question": None,
                "score": 0.0,
                "entry": None,
                "top_matches": [],
                "matched_terms": [],
            }

        normalized_query = preprocess_text(user_question)
        # TF-IDF's default word tokenizer discards punctuation-only operators.
        if "==" in user_question and re.search(r"\bis\b", user_question, re.IGNORECASE):
            equality_entry = next(
                (entry for entry in self.entries if entry["id"] == "equality-identity-001"),
                None,
            )
            if equality_entry is not None:
                return {
                    "answer": equality_entry["answer"],
                    "matched_question": equality_entry["question"],
                    "score": 1.0,
                    "entry": equality_entry,
                    "top_matches": [
                        {"question": equality_entry["question"], "topic": equality_entry["topic"], "score": 1.0}
                    ],
                    "matched_terms": ["==", "is"],
                }

        meaningful_terms = [
            term for term in normalized_query.split()
            if term not in self.vectorizer.get_stop_words()
        ]
        if meaningful_terms == ["python"]:
            intro = next(
                (entry for entry in self.entries if entry["topic"].lower() == "python introduction"),
                None,
            )
            if intro is not None:
                return {
                    "answer": intro["answer"],
                    "matched_question": intro["question"],
                    "score": 1.0,
                    "entry": intro,
                    "top_matches": [
                        {"question": intro["question"], "topic": intro["topic"], "score": 1.0}
                    ],
                    "matched_terms": ["python"],
                }

        query_for_tfidf = self._correct_typos(user_question)
        query_vector = self.vectorizer.transform([query_for_tfidf])
        scores = cosine_similarity(query_vector, self.question_vectors)[0]
        best_index = int(scores.argmax())
        best_score = float(scores[best_index])
        top_matches, matched_terms = self._explain_match(query_vector, scores)

        if best_score < self.threshold:
            return {
                "answer": "I don't have a strong match for that yet. Try one of the suggested topics below or rephrase your question.",
                "matched_question": None,
                "score": best_score,
                "entry": None,
                "top_matches": top_matches,
                "matched_terms": [],
            }

        entry = self.entries[best_index]
        return {
            "answer": entry["answer"],
            "matched_question": entry["question"],
            "score": best_score,
            "entry": entry,
            "top_matches": top_matches,
            "matched_terms": matched_terms,
        }
