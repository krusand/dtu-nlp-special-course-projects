import httpx
from loguru import logger
import json
import pandas as pd
from rapidfuzz.distance import Levenshtein
from rapidfuzz import utils
from dtu_nlp_special_course_projects.data_load.build_local import get_important_properties

WD_API = "https://www.wikidata.org/w/api.php"
WDVECTOR_API_URL = "https://wd-vectordb.wmcloud.org/item/query/"

def pretty_log_json(json_obj, indent=4):
    logger.info(json.dumps(json_obj, indent=indent))

def get_qid_info(qids: list[str]) -> list[dict]:
    """Searches wikidata, and finds the label 
    and description of an entity based on one or more qids

    Use this tool when you need the label and description of a list of qids

    Args:
        qids: list of raw entity qid without prefix
    """
    WD_HEADERS = {
        "User-Agent": "s253844 (mailto:s253844@dtu.dk)",
        "Accept": "application/json"
    }
    qids = [q.removeprefix("wd:") for q in qids]

    params = {
        'action': 'wbgetentities',
        'ids': "|".join(qids),
        'languages': 'en',
        'languagefallback': 1,
        'props': "labels|descriptions",
        'format': 'json',
    }
    response = httpx.get(WD_API, params=params, headers=WD_HEADERS)
    entities = response.json()["entities"]
    return_dict = [{"qid": "wd:"+entities.get(qid, {}).get("id", ""),
                    "label": entities.get(qid, {}).get("labels", {}).get("en", {}).get("value", ""),
                    "description": entities.get(qid, {}).get("descriptions", {}).get("en", {}).get("value", ""),
                    } for qid in qids]

    return return_dict


def get_entity_qid(search_string: str) -> dict:
    """Searches wikidata, and finds the top-1 qid, label 
    and description of an entity based on a search string

    Use this tool when you need the exact qid of a specific entity

    Args:
        search_string: entity name
    """

    WD_HEADERS = {
        "User-Agent": "s253844 (mailto:s253844@dtu.dk)",
        "Accept": "application/json"
    }
    params = {
        'action': 'wbsearchentities',
        'search': search_string, 
        'language': 'en',
        'type': 'item',
        'format': 'json',
        'limit': 1,
    }
    response = httpx.get(WD_API, params=params, headers=WD_HEADERS)
    if len(response.json()["search"]) == 0:
        return {'error': 'empty search result'}

    return {'qid': 'wd:' + response.json()["search"][0].get("id", ""), 
            'label': response.json()["search"][0].get("label", ""),
            'description': response.json()["search"][0].get("description", "")}

def get_entity_qid_vdb(search_string: str) -> list[dict]:
    """Searches wikidata vector-database, and finds the top-3 qid, label 
    and description of an entity based on a search string.

    Use this tool if get_entity_qid returned a wrong value.

    Args:
        search_string: entity name
    """
    WD_HEADERS = {
        "User-Agent": "s253844 (mailto:s253844@dtu.dk)",
        "Accept": "application/json"
    }
    params = {
        'query': search_string,
        'language': 'en',
        'rerank': True,
        'K': 3
    }

    response = httpx.get(WDVECTOR_API_URL, params=params, headers=WD_HEADERS, timeout=40.0)
    responses = response.json()
    if not responses:
            return []
    qids = [res["QID"] for res in responses]
    return get_qid_info(qids)


def search_properties(search_string: str, top_k: int=5) -> list[dict]:
    """
    Search a curated list of properties related to Formula 1 using fuzzy matching.

    Use this tool to get the relevant properties of an entity (qid)

    Args:
        search_string: property name
        top_k: the top 5 matching properties to return
    """
    df = get_important_properties().copy()
    df = df.dropna(subset=['propLabel'])
    df["edit_distance"] = df["propLabel"].apply(
        lambda x: Levenshtein.distance(search_string, 
                                       x, 
                                       processor=utils.default_process))
    df = df.sort_values(by='edit_distance')
    return df.head(top_k).reset_index(drop=True).to_dict('records')


def test():
    res = get_entity_qid("Max verstappen")
    pretty_log_json(res)
    res = get_entity_qid_vdb("Max verstappen")
    pretty_log_json(res)

if __name__ == '__main__':
    test()