from rdflib.plugins.sparql.parser import parseQuery
import dspy
import pandas as pd
import httpx
from loguru import logger
from rapidfuzz.distance import Levenshtein
from rapidfuzz import process, utils

# SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"
SPARQL_ENDPOINT = "https://qlever.dev/api/wikidata"

PREFIXES = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX schema: <http://schema.org/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>

"""


def is_valid_sparql(query: str) -> dict:
    """
    Check whether the given string is valid SPARQL syntax.
    """
    try:
    # Parse to AST
        if "INSERT" in query.upper() or "DELETE" in query.upper():
            return {"valid_sparql": False, 'reason': "Query tried to insert og delete in the SPARQL endpoint"}
        if "wikibase:label" in query:
            return {"valid_sparql": False, 'reason': "Qlever does not support wikibase:label use rdfs:label instead"}
        
        ast = parseQuery(query)

        return {"valid_sparql": True}
    except Exception as e:
        return {"valid_sparql": False, "error_message": str(e)}

def run_sparql_construct(query: str):
    """Runs a SPARQL query using CONSTRUCT, returning .ttl"""
    headers = {
        "User-Agent": "s253844 (mailto:s253844@dtu.dk)",
        "Accept": "text/turtle"
    }
    with httpx.Client(timeout=120) as client:
        try:
            r = client.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
            r.raise_for_status()
            return r.text
        except httpx.HTTPStatusError:
            return {'error': r.text}

def add_prefixes(query: str) -> str:
    return PREFIXES + query


def run_sparql_select(query: str, truncate=bool) -> list[dict]:
    """
    Runs a SPARQL query against a SPARQL endpoint
    """
    headers = {
        "User-Agent": "s253844 (mailto:s253844@dtu.dk)",
        "Accept": "application/sparql-results+json"
    }
    query = add_prefixes(query)
    validation = is_valid_sparql(query)
    if not validation["valid_sparql"]:
        return validation

    with httpx.Client(timeout=20) as client:
        try:
            r = client.post(SPARQL_ENDPOINT, data={"query": query}, headers=headers)
            r.raise_for_status()
            result = r.json()
            bindings = result["results"]["bindings"]

            rows = [{k: v["value"] for k, v in row.items()} for row in bindings]
            return {
                "rows": rows[:30] if truncate else rows,
                "total_rows": len(rows),
                "truncated": len(rows) > 30 and truncate,
            }
        except httpx.HTTPStatusError:
            return {'error': r.text}
        except httpx.RequestError as e:
            return {'error': f"Request failed: {e}"}


def test():
    return




if __name__ == '__main__':
    test()
