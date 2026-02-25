#!/usr/bin/env python3

import argparse
import sys
from utils.text_cleaner import check_match, cleaner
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

    inverted_index = InvertedIndex()

    match args.command:
        case "search":
            print(f"Searching for: {args.query}")
            try:
                inverted_index.load()
            except FileNotFoundError:
                print("Index does not exist. Try building it")
                sys.exit()
            results = []
            # Iterate over each token in query
            ## Get tokens in query
            tokens = cleaner(input=args.query, stopwords=get_stopwords())
            ## Use inverted index to get any matching documents for each token
            ## Return 5 results
            for token in tokens:
                if len(results) == 5:
                    break
                ## Gets document ids
                found_documents = inverted_index.get_documents(term=token)
                if found_documents is not None and len(found_documents) > 0:
                    results.extend(found_documents)
            # Print resulting document titles and IDs
            for i, result in enumerate(results[:5]):
                # Have ids -- need to get titles
                print(f"{i+1}. {inverted_index.docmap[result]}")

        case "build":
            # Build inverted index and save to disk
            inverted_index.build(movies=get_movies()["movies"])
            inverted_index.save()
            # Print message containing the first ID of the document for the token
        case _:
            parser.print_help()


if __name__ == "__main__":
    main()
