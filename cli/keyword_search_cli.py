#!/usr/bin/env python3

import argparse
from utils.text_cleaner import check_match
from utils.inverted_index import InvertedIndex
from utils.stopwords import get_stopwords
from utils.movies import get_movies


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

    _ = subparsers.add_parser("build", help="Build!")

    args = parser.parse_args()

    match args.command:
        case "search":
            print(f"Searching for: {args.query}")
            possible_matches = return_result(query=args.query)
            for i, movie in enumerate(possible_matches):
                if i > 4:
                    break
                print(f"{i + 1}. {movie}")
        case "build":
            # Build inverted index and save to disk
            inverted_index = InvertedIndex()
            inverted_index.build(movies=get_movies()["movies"])
            inverted_index.save()
            # Print message containing the first ID of the document for the token
        case _:
            parser.print_help()


if __name__ == "__main__":
    main()
