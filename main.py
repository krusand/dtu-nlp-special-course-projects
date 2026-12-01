from loguru import logger

import dspy
import os
from dotenv import load_dotenv
from dspy.utils.callback import BaseCallback

from dtu_nlp_special_course_projects.kg.entity_linking import get_entity_qid, get_entity_qid_vdb, get_qid_info, search_properties
from dtu_nlp_special_course_projects.kg.sparql import run_sparql_select, is_valid_sparql
from dtu_nlp_special_course_projects.kg.sparql_examples import get_sparql_examples
from dtu_nlp_special_course_projects.rag.retriever import get_steward_document, search_steward_documents, car_nr_to_driver, driver_to_car_nr
from utils import get_current_time

SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"

class SystemQuery(dspy.Signature):
    """
    Answer the user's question about any Formula One related question.
    If the question is not Formula One related, say it is not your purpose
    to answer such question.

    You should use wikidata knowledge graph and/or steward PDFs to answer the question.
    Try to fact check with both sources if possible.
    """
    question: str = dspy.InputField(desc="User question in natural language about Formula one.")
    answer: str = dspy.OutputField(desc="Final factual answer to the user's question, in natural language.")
    sparql: str | None = dspy.OutputField(desc="Final SPARQL query which resulted in the factual answer to the user's question")
    doc_id: str | None = dspy.OutputField(desc="Final doc_id which has the factual answer to the user's question")


load_dotenv(".env")
API_KEY = os.getenv("CAMPUSAI_API_KEY")
MODEL = os.getenv("CAMPUSAI_MODEL")
API_URL = os.getenv("CAMPUSAI_API_URL")


class ReActTraceCallback(BaseCallback):
    def on_lm_start(self, call_id, instance, inputs):
        print("\n[LM] Thinking...", flush=True)

    # def on_module_end(self, call_id, outputs, exception=None):
    #     # Fires after each ReAct step (dspy.Predict) and after extract
    #     if outputs is not None and hasattr(outputs, "next_thought"):
    #         print(f"[Thought] {outputs.next_thought}", flush=True)

    def on_tool_start(self, call_id, instance, inputs):
        print(f"[Tool ->] {instance.name}({inputs})", flush=True)

    def on_tool_end(self, call_id, outputs, exception=None):
        if exception:
            print(f"[Tool !] Error: {exception}", flush=True)
        else:
            print(f"[Tool <-] {str(outputs)[:1000]}", flush=True)

# Move to entity linking when doing fastapi

def main(): 

    react_agent = dspy.ReAct(
        SystemQuery,
        tools=[
            run_sparql_select, # runs select SPARQL against QLever
            is_valid_sparql, # optional syntax checker
            get_entity_qid, # label → wd:Qxx
            get_entity_qid_vdb, # label → wd:Qxx, but more relaxed
            get_qid_info, # qids -> label, description
            get_current_time,
            get_sparql_examples,
            search_properties,
            get_steward_document,
            search_steward_documents,
            car_nr_to_driver,
            driver_to_car_nr
        ],
        max_iters=25, # how many Thought/Action steps it may take
    )
    lm = dspy.LM(
        'openai/' + MODEL,
        api_base=API_URL,
        api_key=API_KEY,
        temperature=0,
        max_tokens=4096,
        num_retries=1
    )
    dspy.configure(lm=lm,
        adapter=dspy.ChatAdapter(use_native_function_calling=False),
        callbacks=[ReActTraceCallback()]
        )
    pred = react_agent(question="Who finished first at the 2026 Qatar GP?")
    logger.info(pred.answer)
    # logger.info(pred.history)
    logger.info(pred.sparql)
    # logger.info(pred.termination_reason)


if __name__ == "__main__":
    main()
