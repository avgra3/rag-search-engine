#!/usr/bin/env python3

import argparse
import sys
from utils.text_cleaner import check_match, cleaner
from utils.inverted_index import InvertedIndex
from utils.stopwords import get_stopwords
from utils.movies import get_movies
from utils.calculations import idf_calc, tfidf_calc
from utils.constants import BM25_K1


def return_result(query: str) -> list[str]:
    stopwords = get_stopwords()
    movies = get_movies()["movies"]
    results = []
    for movie in movies:
        title = movie["title"]
        if check_match(query=query, compare=title, stopwords=stopwords):
            results.append(title)
    return results


def bm25_idf_command(term: str, ii: InvertedIndex) -> float:
    ii.load()
    bm25_idf = ii.get_bm25_idf(term=term)
    return bm25_idf


def bm25_tf_command(
    term: str, doc_id: int, ii: InvertedIndex, k1: float = BM25_K1
) -> float:
    ii.load()
    bm25_tf = ii.get_bm25_tf(doc_id=doc_id, term=term, k1=k1)
    return bm25_tf


def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    search_parser = subparsers.add_parser("search", help="Search movies using BM25")
    search_parser.add_argument("query", type=str, help="Search query")

    _ = subparsers.add_parser("build", help="Build the index")
    tf_parser = subparsers.add_parser("tf", help="Counter for terms")
    tf_parser.add_argument("doc_id", type=int, help="Document ID number")
    tf_parser.add_argument("term", type=str, help="Term to search")

    idf_parser = subparsers.add_parser("idf", help="Calculate idf")
    idf_parser.add_argument("term", type=str, help="term to calculate idf on")

    tfidf_parser = subparsers.add_parser("tfidf", help="Calculate td-idf")
    tfidf_parser.add_argument("doc_id", type=int, help="Document ID")
    tfidf_parser.add_argument("term", type=str, help="Term to calculate idf on")

    bm25ifd_parser = subparsers.add_parser(
        "bm25idf", help="Calculate the BM25 iDF for a given term"
    )
    bm25ifd_parser.add_argument(
        "term", type=str, help="Term to get the BM25 IDF score for"
    )

    bm25_tf_parser = subparsers.add_parser(
        "bm25tf", help="Get BM25 TF score for a given document ID and term"
    )
    bm25_tf_parser.add_argument("doc_id", type=int, help="Document ID")
    bm25_tf_parser.add_argument("term", type=str, help="Term to get BM25 TF score for")
    bm25_tf_parser.add_argument(
        "k1", type=float, nargs="?", default=BM25_K1, help="Tunable BM25 K1 parameter"
    )

    args = parser.parse_args()

    inverted_index = InvertedIndex()

    match args.command:
        case "search":
            inverted_index.load()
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
                print(f"{i + 1}. {inverted_index.docmap[result]}")
        case "build":
            # Build inverted index and save to disk
            inverted_index.build(movies=get_movies()["movies"])
            inverted_index.save()
            # Print message containing the first ID of the document for the token
        case "tf":
            inverted_index.load()
            if args.doc_id is not None and args.term is not None:
                count = inverted_index.get_tf(doc_id=args.doc_id, term=args.term)
                print(f"{args.term} appears {count} times")
        case "idf":
            inverted_index.load()
            # Get total_doc_count
            total_doc_count = len(inverted_index.docmap.keys())
            # get term_match_doc_count
            tokenized_term = cleaner(input=args.term, stopwords=get_stopwords())
            term_match_doc_count = len(inverted_index.index[tokenized_term[0]])
            idf = idf_calc(
                total_doc_count=total_doc_count,
                term_match_doc_count=term_match_doc_count,
            )
            print(f"Inverse document frequency of '{args.term}': {idf:.2f}")
        case "tfidf":
            # Take doc_id and term as arg
            # load the index and docmap from disk
            # calc tf-idf score
            # print tf-idf value
            inverted_index.load()
            total_doc_count = len(inverted_index.docmap.keys())
            tokenized_term = cleaner(input=args.term, stopwords=get_stopwords())
            term_match_doc_count = len(inverted_index.index[tokenized_term[0]])
            idf = idf_calc(
                total_doc_count=total_doc_count,
                term_match_doc_count=term_match_doc_count,
            )
            tf = inverted_index.get_tf(doc_id=args.doc_id, term=args.term)
            tfidf_score = tfidf_calc(tf=tf, idf=idf)
            print(
                f"TF-IDF score of '{args.term}' in document '{args.doc_id}': {tfidf_score:.2f}"
            )
        case "bm25idf":
            bm25_idf = bm25_idf_command(term=args.term, ii=inverted_index)
            print(f"BM25 IDF score of '{args.term}': {bm25_idf:.2f}")
        case "bm25tf":
            bm25_tf = bm25_tf_command(
                term=args.term, doc_id=args.doc_id, ii=inverted_index, k1=args.k1
            )
            print(
                f"BM25 TF score of '{args.term}' in document '{args.doc_id}': {bm25_tf:.2f}"
            )
        case _:
            parser.print_help()


if __name__ == "__main__":
    main()
