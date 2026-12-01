
# Current/past teams of a driver with start/end dates (p:P54 / ps:P54 / pq:P580 / pq:P582 / wb:rank).
# Team principal (wdt:P1037 / wdt:P488) and drivers for a team.
# World Drivers' Championship titles won by a driver.
# Driver nationality (wdt:P27)
# Birth date (wdt:P569), and circuit details.


questions = ['Who won each race of the 2026 Formula one season?',
             'What Formula one races did wd:Q15074165 (Esteban Ocon) participate in?',
             'What teams did Lewis Hamilton drive for and for what periods?',
             'What teams does Alexander Albon drive for?',
             'What drivers has driven for Williams Racing, including their stint periods?',
             'What is the nationality of Liam Lawson?',
             'Get all subject-predicate-objects of Charles Leclerc',
             ]

queries = [
    """
    SELECT distinct ?event ?eventLabel ?winner ?winnerLabel (YEAR(?date_of_season) AS ?year)
    WHERE {
    ?season wdt:P31 wd:Q108861375 .
    ?season wdt:P585|wdt:P580 ?date_of_season .
    FILTER(year(?date_of_season) = 2026)

    { # Look into the has_parts of for example 2026 season https://www.wikidata.org/wiki/Q115942640, where the winner is located in most
    ?season p:P527 ?race_container .
        ?race_container ps:P527 ?event .
        ?race_container pq:P1346 ?winner .
    }
    
    UNION
    {
    ?event wdt:P361|^wdt:P527 ?season .
    ?event wdt:P1346 ?winner .
    }

    ?event rdfs:label ?eventLabel . FILTER (LANG(?eventLabel) = 'en')
    ?winner rdfs:label ?winnerLabel . FILTER (LANG(?winnerLabel) = 'en')
    }
    ORDER BY desc(?date_of_event)""",
    """
    SELECT distinct ?race ?raceLabel 
    WHERE {
    wd:Q15074165 (wdt:P1344|^wdt:P710) ?race .
    ?race rdfs:label ?raceLabel . FILTER (LANG(?raceLabel) = "en")
    }""",
    """
    select ?team ?teamLabel ?start_time ?end_time
    where {
    wd:Q9673 p:P54 ?teamcontainer .
    ?teamcontainer ps:P54 ?team .
    OPTIONAL { ?team rdfs:label ?teamLabel . FILTER (LANG(?teamLabel) = 'en')}
    OPTIONAL { ?teamcontainer pq:P580 ?start_time . } 
    OPTIONAL { ?teamcontainer pq:P582 ?end_time . }
}
""",
    """
    select ?team ?teamLabel
    where {
    wd:Q16149172 wdt:P54 ?team .
    ?team rdfs:label ?teamLabel filter(LANG(?teamLabel) = 'en')
    }""",
    """
    SELECT ?driver ?driverLabel ?startTime ?endTime 
    WHERE {
    ?driver p:P54 ?member_of_sport_container . # get all the member of sport team containers
    ?member_of_sport_container ps:P54 wd:Q171337 . # from those containers, grab only those who have entity williams racing
    
    OPTIONAL { ?member_of_sport_container pq:P580 ?startTime . }
    OPTIONAL { ?member_of_sport_container pq:P582 ?endTime . }
    
    ?driver rdfs:label ?driverLabel . FILTER(LANG(?driverLabel) = 'en')
    }""",
    """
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
    }
    """,
    """
    SELECT ?p ?o WHERE { wd:Q17541912 ?p ?o }
    """,
]

def get_sparql_examples() -> list[dict]:
    """
    Get example F1 SPARQL example queries
    """
    return [{'question': question,'sparql': query} for question, query in zip(questions, queries)]
