import json
from pathlib import Path


def get_movies():
    movies_file = Path("./data/movies.json")
    with open(movies_file, "r") as f:
        obj = json.load(f)
    return obj
