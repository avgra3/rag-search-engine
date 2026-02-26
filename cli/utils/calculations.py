import math


def idf_calc(total_doc_count: int, term_match_doc_count: int) -> float:
    return math.log((total_doc_count + 1) / (term_match_doc_count + 1))


def tfidf_calc(tf: int, idf: float) -> float:
    return tf * idf
