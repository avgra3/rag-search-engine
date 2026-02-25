from pathlib import Path


def get_stopwords() -> list[str]:
    stopwords_file = Path("./data/stopwords.txt")
    with open(stopwords_file) as f:
        stopwords = f.read().splitlines()
    return stopwords
