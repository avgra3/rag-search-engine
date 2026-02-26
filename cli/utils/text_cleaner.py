import string
from nltk.stem import PorterStemmer


def check_match(query: str, compare: str, stopwords: list[str]) -> bool:
    cleaned_query: list[str] = cleaner(input=query, stopwords=stopwords)
    cleaned_compare: list[str] = cleaner(input=compare, stopwords=stopwords)
    for query_item in cleaned_query:
        for compare_item in cleaned_compare:
            if query_item in compare_item:
                return True
    return False


def cleaner(input: str, stopwords: list[str]) -> list[str]:
    stemmer = PorterStemmer()
    no_stopwords = remove_stopwords(
        input=tokenizer(input=remove_punctuation(input=input)), stopwords=stopwords
    )
    return [stemmer.stem(token) for token in no_stopwords]


def tokenizer(input: str) -> list[str]:
    result = [item for item in input.split() if item.strip() != ""]
    return result


def remove_whitespace(input: str) -> str:
    new_format = str.maketrans("", "", string.whitespace)
    input = input.translate(new_format)
    return input


def remove_punctuation(input: str) -> str:
    new_format = str.maketrans("", "", string.punctuation)
    input = input.translate(new_format)
    return input.lower()


def remove_stopwords(input: list[str], stopwords: list[str]) -> list[str]:
    no_stopwords = []
    for word in input:
        if word not in stopwords:
            no_stopwords.append(word)
    return no_stopwords
