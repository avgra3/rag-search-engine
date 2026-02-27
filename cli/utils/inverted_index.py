from .text_cleaner import cleaner
from .stopwords import get_stopwords
import pickle
from pathlib import Path
from collections import Counter
from typing import Any
from collections import defaultdict
import math
from .constants import BM25_K1


class InvertedIndex:
    def __init__(self) -> None:
        self.index: dict[str, set[int]] = defaultdict(set)
        self.docmap: dict[int, str] = {}
        self.term_frequencies: dict[int, Counter] = {}

    def __add_document(self, doc_id: int, text: str) -> None:
        tokenized = cleaner(input=text, stopwords=get_stopwords())
        for token in tokenized:
            self.index[token].add(doc_id)

        if doc_id in self.term_frequencies:
            self.term_frequencies[doc_id].update(tokenized)
        else:
            self.term_frequencies[doc_id] = Counter(tokenized)

    def get_tf(self, doc_id: int, term: str) -> int:
        # tokenize the term
        tokenized_term = cleaner(input=term, stopwords=get_stopwords())
        if len(tokenized_term) > 1:
            raise Exception(
                f"term ({term}) should only be 1 token, got ({len(tokenized_term)})"
            )
        try:
            return self.term_frequencies[doc_id][tokenized_term[0]]
        except KeyError:
            return 0

    def get_bm25_tf(self, doc_id: int, term: str, k1=BM25_K1) -> float:
        raw_tf = self.get_tf(doc_id=doc_id, term=term)
        return (raw_tf * (k1 + 1)) / (raw_tf + k1)

    def get_bm25_idf(self, term: str) -> float:
        # N = total number of documents
        # df is the document frequency
        # log((N-df+0.5)/(df+0.5)+1)
        tokenized = cleaner(input=term, stopwords=get_stopwords())
        if len(tokenized) > 1:
            raise Exception(f"{term}: tokenized term is greater than 1: {tokenized}")
        N = len(self.docmap)
        df = len(self.index[tokenized[0]])
        return math.log((N - df + 0.5) / (df + 0.5) + 1)

    def get_documents(self, term: str) -> set[int]:
        # get the set of document IDs for a given token
        # return them as a sorted list
        lowered_term = term.lower()
        try:
            return self.index[lowered_term]
        except KeyError:
            return set()

    def build(self, movies: list[dict[str, Any]]):
        # Should iterate through all the movies,
        # and add them to both the index and the docmap
        for movie in movies:
            self.__add_document(
                doc_id=movie["id"], text=f"{movie['title']} {movie['description']}"
            )
            self.docmap[movie["id"]] = movie["title"]

    def save(self):
        cache_dir = Path("cache")
        cache_dir.mkdir(parents=False, exist_ok=True)
        with open(cache_dir / "index.pkl", "wb") as f:
            pickle.dump(self.index, f)
        with open(cache_dir / "docmap.pkl", "wb") as f:
            pickle.dump(self.docmap, f)
        with open(cache_dir / "term_frequencies.pkl", "wb") as f:
            pickle.dump(self.term_frequencies, f)

    def load(self):
        cache_dir = Path("cache")
        try:
            with open(cache_dir / "index.pkl", "rb") as f:
                self.index = pickle.load(f)
        except FileNotFoundError:
            raise FileNotFoundError
        try:
            with open(cache_dir / "docmap.pkl", "rb") as f:
                self.docmap = pickle.load(f)
        except FileNotFoundError:
            raise FileNotFoundError
        try:
            with open(cache_dir / "term_frequencies.pkl", "rb") as f:
                self.term_frequencies = pickle.load(f)
        except FileNotFoundError:
            raise FileNotFoundError
