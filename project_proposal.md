# Formula 1 Q&A

My idea for a project is to enable CampusAI (Qwen 3.8 27b) to answer formula 1 related questions. Currently, Qwen falls short on anything after the 2024 season.

Examples of questions I asked CampusAI, where it failed:
Q: Who won the 2026 mexican grand prix
CampusAI: I don't have reliable information about a 2026 Mexican Grand Prix result—my knowledge may not cover that event...
The correct answer: Max Verstappen

Q: What f1 team does esteban ocon drive for?
CampusAI: As of the latest information available to me, Esteban Ocon drives for McLaren. He joined McLaren for the 2024 season after spending several years with Alpine (Renault). That said, driver lineups can change between seasons, and I'm not certain whether this is still the case in 2026. If you'd like to confirm his current team for the 2026 season, the official F1 website or McLaren's site would be the best source. Would you like me to help with anything else F1-related?
The correct answer: As of recently, Esteban Ocon drove for Haas F1 team, but recently he was fired. 
*Esteban Ocon did not drive for McLaren in 2024, so Qwen answer is false.

The project thus consists of finding information about Formula 1 2026 season. I see that this can be done in a couple of different ways.
- Knowledge graph of Formula 1 in 2026 (possible extension to earlier years): Driver -> drives for -> team. Driver -> won -> Mexico Grand Prix. Driver -> has team boss -> Team boss.
- RAG using FIA Steward PDFs, accessible through https://www.fia.com/documents/championships/fia-formula-one-world-championship-14/season/season-2026-2072: These documents contain information about penalties of drivers. This includes some semi-structured pdfs, with natural language. Could be relevant for queries asking about post-race penalties as an example. The relevant tools for this would probably be a hybrid retrieval strategy, since some words, for example names of drivers, or car numbers are probably best retrieved with a non-semantic strategy. 
- RAG on the FIA sporting code. The rules of the sport, which could be used in explaining penalties.
- FastF1 Python API: A structured API for F1 session results. I would need to generate functions to return different facts about a race weekend. For example get_qualifying_positions would answer who placed where in qualifying. This would probably need to be simple, because the api contains a lot of data. Caching most results of the 2026 season so far would be a good idea. 

Relevant endpoints are:
- `/api/v1/ask` -> dynamic response given the query
- `/api/v1/driver` -> Returns the information in the system about a specific driver
- `/api/v1/team` -> Returns the information in the system about a specific team

More could also be made, but I see the main endpoint to be /ask/.

For the application to work with the main endpoint, and not have too much latency, a decision model could decide the query routing. So when a user asks a query, a decision model should decide whether it is most relevant to query the knowledge graph, PDFs, and/or FastF1 session (tool calling). 

There are multiple evaluations which can be done:
1. Evaluation of queries: Testing this can be done with predefined questions. For deterministic queries, the answer is given (who won the mexican grand prix 2026 = Max Verstappen). For questions which require a more verbose answer, I could use the LLM-as-a-judge to assess whether the query was sufficiently answered. 
2. Evaluate the tool calling of the decision model: For each question, one or more tools are listed. The decision, of the decision model can then be compared to the list.


I am not sure whether this is too much work. I think a good idea would be defer to FastF1 API as the least priority since it does not cover too much of the course material, and instead focus on knowledge graph and RAG. If time permits, then implement the FastF1 API calls.


