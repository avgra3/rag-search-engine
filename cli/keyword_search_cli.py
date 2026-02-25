#!/usr/bin/env python3

import argparse
import json
from pathlib import Path
from utils.text_cleaner import check_match

def get_stopwords() -> list[str]:
    stopwords_file = Path("./data/stopwords.txt")
    with open(stopwords_file) as f:
        stopwords = f.read().splitlines()
    return stopwords

def get_movies():
    movies_file = Path("./data/movies.json")
    with open(movies_file, "r") as f:
        obj = json.load(f)
    return obj

def return_result(query: str) -> list[str]:
    stopwords = get_stopwords()
    movies = get_movies()["movies"]
    results = []
    for movie in movies:
        title = movie["title"]
        if check_match(query=query, compare=title, stopwords=stopwords):
            results.append(title)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    search_parser = subparsers.add_parser("search", help="Search movies using BM25")
    search_parser.add_argument("query", type=str, help="Search query")

    args = parser.parse_args()

    match args.command:
        case "search":
            print(f"Searching for: {args.query}")
            possible_matches = return_result(query=args.query)
            for i, movie in enumerate(possible_matches):
                if i > 4:
                     break
                print(f"{i+1}. {movie}")
        case _:
            parser.print_help()


if __name__ == "__main__":
    main()
