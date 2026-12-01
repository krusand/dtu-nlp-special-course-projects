from loguru import logger
import pandas as pd
from rdflib import Graph
import pickle
import os

from dtu_nlp_special_course_projects.kg.sparql import run_sparql_construct, run_sparql_select


def get_driver_qids(test: bool = False, limit: int = -1) -> str:
    if test:
        return "wd:Q2239218" # Max verstappen
    query = """
    PREFIX wd: <http://www.wikidata.org/entity/>
    PREFIX wdt: <http://www.wikidata.org/prop/direct/>
    PREFIX wikibase: <http://wikiba.se/ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    PREFIX schema: <http://schema.org/>

    select ?driver 
    where { ?driver wdt:P106 wd:Q10841764}
    """

    if limit != -1:
        query = query + f'\nlimit {limit}'
    result = run_sparql_select(query=query)
    result = ["wd:"+get_id(driver["driver"]) for driver in result["rows"]]
    return " ".join(result)

def get_grand_prix_qids(test: bool = False, limit: int = -1) -> str:
    if test:
        return "wd:Q2239218"
    query = """
    PREFIX wd: <http://www.wikidata.org/entity/>
    PREFIX wdt: <http://www.wikidata.org/prop/direct/>
    PREFIX wikibase: <http://wikiba.se/ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    PREFIX schema: <http://schema.org/>

    select ?grand_prix 
    where {?grand_prix wdt:P31 wd:Q11924610}"""

    if limit != -1:
        query = query + f'\nlimit {limit}'
    result = run_sparql_select(query=query)

    result = ["wd:"+get_id(grand_prix["grand_prix"]) for grand_prix in result["rows"]]
    return " ".join(result)

def get_staff_and_team_qids(test: bool = False, limit: int = -1) -> str:
    if test:
        return 'wd:Q16300222', 'wd:Q90005'
    
    query = """
    PREFIX wd: <http://www.wikidata.org/entity/>
    PREFIX wdt: <http://www.wikidata.org/prop/direct/>
    PREFIX wikibase: <http://wikiba.se/ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    PREFIX schema: <http://schema.org/>

    select distinct ?team ?person
    where {
        ?team wdt:P31 wd:Q10497835 .
        ?person wdt:P108|wdt:P54 ?team .
    }
    """
    if limit != -1:
        query = query + f'\nlimit {limit}'

    result = run_sparql_select(query=query)
    teams = []
    persons = []
    for res in result["rows"]:
        team = 'wd:'+ get_id(res["team"])
        person = 'wd:'+ get_id(res["person"])
        teams.append(team)
        persons.append(person)
    return " ".join(teams), " ".join(persons)

def get_important_properties() -> pd.DataFrame:
    """
    Gets most important team, person, driver, grand prix properties

    Returns a dict with a list of distinct (?prop ?propLabel)
    """
    FILE_NAME = "cache/properties.pkl"
    os.makedirs("cache", exist_ok=True)
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "rb") as input_file:
            df = pickle.load(input_file)
        return df

    team_qids, person_qids = get_staff_and_team_qids()
    driver_qids = get_driver_qids()
    grand_prix_qids = get_grand_prix_qids()

    query = f"""
    SELECT distinct ?prop ?propLabel (COUNT(*) AS ?cnt)
    WHERE {{
    VALUES ?entities {{ {team_qids} {person_qids} {driver_qids} {grand_prix_qids} }}
    ?entities ?p ?statement .        # Copenhagen (Q1748) -> statement node
    ?prop wikibase:claim ?p ;       # Property IRI (wd:P...) matching claim predicate (p:P...)
            wikibase:statementProperty ?ps ;
            wikibase:propertyType ?ptype .

    FILTER(?ptype != wikibase:ExternalId)
    
    OPTIONAL {{ ?prop rdfs:label ?propLabel . FILTER(LANG(?propLabel) = 'en') }}

    }}
    GROUP BY ?prop ?propLabel
    ORDER BY DESC(?cnt)
    """

    result = run_sparql_select(query=query, truncate=False)
    
    df = pd.DataFrame.from_records(result["rows"])
    df["prop"] = df["prop"].apply(lambda x: "wdt:" + get_id(x))

    with open(FILE_NAME, "wb") as output_file:
        pickle.dump(df, output_file)

    return df

def get_id(uri: str) -> str:
    # "https://keyboards.wikibase.cloud/entity/Q1" -> "Q1"
    return f"{uri.rsplit('/', 1)[-1]}"

def construct_query_1():
    team_qids, person_qids = get_staff_and_team_qids(test=True)
    driver_qids = get_driver_qids()
    grand_prix_qids = get_grand_prix_qids(test=True)
    
    QUERY_1 = f"""
    PREFIX wd: <http://www.wikidata.org/entity/>
    PREFIX wdt: <http://www.wikidata.org/prop/direct/>
    PREFIX wikibase: <http://wikiba.se/ontology#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
    PREFIX schema: <http://schema.org/>
    CONSTRUCT {{
        ?s ?p ?o .
        ?s rdfs:label ?sLabel .
        ?s skos:altLabel ?sAlt .
        ?s schema:description ?sDesc .
        ?o rdfs:label ?oLabel .
    }}
    WHERE {{
        VALUES ?s {{ {driver_qids} {grand_prix_qids} {team_qids} {person_qids} }} 
        ?s ?p ?o .
        ?propItem wikibase:directClaim ?p ;
            wikibase:propertyType ?ptype ;
            rdfs:label ?pLabel .
        FILTER(LANG(?pLabel) = "en")
        FILTER(?ptype != wikibase:ExternalId)
        OPTIONAL {{ ?s rdfs:label ?sLabel . FILTER(LANG(?sLabel) = "en") }}
        OPTIONAL {{ ?s skos:altLabel ?sAlt . FILTER(LANG(?sAlt) = "en") }}
        OPTIONAL {{ ?s schema:description ?sDesc . FILTER(LANG(?sDesc) = "en") }}
        OPTIONAL {{ ?o rdfs:label ?oLabel . FILTER(LANG(?oLabel) = "en") }}
    }}"""

    result = run_sparql_construct(query=QUERY_1)

    return result

def build_graph(response):
    g = Graph()
    g.parse(data=response, format='turtle')
    g.serialize("data/kg/f1.nt", format='nt')

if __name__ == '__main__':
    result = construct_query_1()
    logger.info(result)
    build_graph(result)


