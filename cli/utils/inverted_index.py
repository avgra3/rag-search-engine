from .text_cleaner import cleaner
from .stopwords import get_stopwords
import pickle
from pathlib import Path


class InvertedIndex:
    def __init__(self) -> None:
        self.index: dict[str, list[int]] = {}
        self.docmap: dict[int, str] = {}

    def __add_document(self, doc_id: int, text: str) -> None:
        tokenized = cleaner(input=text, stopwords=get_stopwords())
        for token in tokenized:
            self.index.setdefault(token, []).append(doc_id)

    def get_documents(self, term: str) -> list[int]:
        # get the set of document IDs for a given token
        # return them as a sorted list
        lowered_term = term.lower()
        try:
            return self.index[lowered_term]
        except KeyError:
            return []

    def build(self, movies: list[dict[str, any]]):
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
