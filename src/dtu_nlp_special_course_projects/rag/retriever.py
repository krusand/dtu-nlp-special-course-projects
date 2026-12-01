from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import wikipedia as wp
import pandas as pd
import json
from io import StringIO, BytesIO
from rapidfuzz.distance import Levenshtein
from rapidfuzz import process

PATH_RAG_DOCS = "data/rag_docs/chunks.json"

TF_IDF_PARAMS = {
    "stop_words": "english",
    "lowercase": True,
    "token_pattern": r"(?u)\b\w+\b",
}

class SparseEncoder:
    def __init__(self, method, params: dict):
        self.method = method
        self.fitted = None
        if self.method == 'tfidf':
            self.encoder: TfidfVectorizer = TfidfVectorizer(**params)
            self.fitted = False
        elif self.method == 'countvect':
            self.encoder: CountVectorizer = CountVectorizer(**params)
            self.fitted = False
        else:
            raise NotImplementedError

    def fit(self, data):
        self.encoder.fit(data)
        self.fitted = True

    def fit_transform(self, data):
        data_enc = self.encoder.fit_transform(data)
        self.fitted = True
        return data_enc

    def transform(self, data):
        assert self.fitted, "Encoder is not fitted"
        return self.encoder.transform(data)

def get_corpus() -> pd.DataFrame:
    with open(PATH_RAG_DOCS, "r") as fp:
        chunks = json.load(fp)

    corpus = pd.DataFrame.from_records(chunks)
    return corpus

def search_steward_documents(query:str, top_k: int = 5) -> dict:
    """
    Retrieve steward documents using similarity score.
    Drivers are referred to as their driver numbers.
    """
    corpus = get_corpus()
    encoder = SparseEncoder(method='tfidf', params=TF_IDF_PARAMS)
    encoded_data = encoder.fit_transform(corpus["text"])
    query_encoded = encoder.transform([query])
    scores = cosine_similarity(query_encoded, encoded_data)[0]
    best_idxs = list(scores.argsort()[::-1][:top_k])

    results: list[dict] = [{"doc_id": str(corpus.iloc[i]["doc_id"]),
                            "chunk_index": int(corpus.iloc[i]["chunk_index"]),
                            "text": str(corpus.iloc[i]["text"]),
                            "score":     float(scores[i])} for i in best_idxs]
    
    return {"query": query,
            "results": results,
            "mode": 'Sparse',
            "top_k": top_k}

def get_steward_document(doc_id: str) -> dict:
    """
    Returns the full steward document of a doc_id, usually of the form:
    {year}_{race}_{'summons'|'provisional'|'infringement'|other}_{car_nr}.pdf

    Use after you have found the document using 'search_steward_documents'
    """
    
    corpus = get_corpus()
    corpus_sr = corpus[corpus["doc_id"] == doc_id]
    text = "\n".join(corpus_sr["text"].tolist())

    return {"query": doc_id,
            "results": text}    

def load_driver_numbers(reverse: bool = False) -> dict:
    full_page = wp.page("List_of_Formula_One_driver_numbers")
    html = full_page.html().encode("UTF-8")
    driver_numbers = pd.read_html(BytesIO(html), encoding='utf-8')[2]
    df = (driver_numbers
     .sort_values("Last used", ascending=False)
     .groupby(["No."])
     .first()
     .reset_index()
     )

    mapper = dict()
    for i, row in df[["No.", "Driver"]].iterrows():
        try:
            driver_nr = int(row["No."])
            driver = row["Driver"]

            if reverse:
                mapper[driver] = driver_nr
            else: 
                mapper[driver_nr] = driver
        except:
            continue

    return mapper


def car_nr_to_driver(driver_number: int) -> str:
    """Get the driver who most recently used a specific car number"""
    mapper = load_driver_numbers()
    driver = mapper.get(driver_number)
    return driver

def driver_to_car_nr(driver: str) -> int:
    """Get a drivers car number"""

    mapper = load_driver_numbers(reverse=True)
    matching_driver = process.extract(driver, list(mapper.keys()), limit=1)[0][0]
    nr = int(mapper[matching_driver])
    return nr

