import os
from loguru import logger

from tests import _PATH_SRC_PROJ
from dtu_nlp_special_course_projects.kg.sparql import run_sparql_select
from dtu_nlp_special_course_projects.kg.entity_linking import (
    get_entity_qid,
    get_entity_qid_vdb,
    get_qid_info,
    search_properties,
)

def test_search_properties():
    property_label = "work location"
    pid = "wdt:P937"
    result = search_properties(property_label, top_k=1)[0]

    assert result["propLabel"] == property_label
    assert result["prop"].endswith(pid)


def test_run_sparql_select():
    query = """
    SELECT DISTINCT ?country ?countryLabel ?predicate
    WHERE {
    {
        wd:Q59180330 wdt:P1532 ?country .
        BIND(wdt:P1532 AS ?predicate)
    }
    UNION
    {
        wd:Q59180330 wdt:P27 ?country .
        BIND(wdt:P27 AS ?predicate)
    }
    
    OPTIONAL { ?country rdfs:label ?countryLabel . FILTER(LANG(?countryLabel) = 'en')} 
    }"""

    result = run_sparql_select(query=query, truncate=False)
    rows = result["rows"][0]
    total_rows = result["total_rows"]
    truncated = result["truncated"]

    assert rows["countryLabel"] == "New Zealand"
    assert rows["country"].endswith("Q664")
    assert total_rows == 1
    assert truncated == False


def test_get_entity_qid():
    qid = "wd:Q16149172"
    entity_label = "Alexander Albon"
    qid_result = get_entity_qid(search_string=entity_label)["qid"]

    assert qid == qid_result


def test_get_entity_qid_vdb():
    qid = "wd:Q9673"
    entity_labels = ["Lewis Hamilton", "Lewis Hamiltn Racing Driver", "F1 driver Lewis"]
    for entity_label in entity_labels:
        qid_result = get_entity_qid_vdb(search_string=entity_label)[0]["qid"]
        assert qid == qid_result


def test_get_info():
    qid = "Q90005"
    entity_label = "Toto Wolff"
    result = get_qid_info([qid])

    assert result[0]["label"] == entity_label


def test_get_entity_info_pipeline():
    qid_factual = "wd:Q9673"
    entity_label_factual = "Lewis Hamilton"
    qid = get_entity_qid_vdb(entity_label_factual)[0]["qid"]
    entity_label = get_qid_info([qid])[0]["label"]

    assert qid_factual == qid
    assert entity_label_factual == entity_label
