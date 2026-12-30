import json  # to send the results to the llm as text
import re  # to cut the question in sentences
from langchain.tools import tool  # like in TP3
from rag import retrieve, MIN_SCORE, TOP_K  # my old retriever, its minimum score and its 4 chunks
from sql_tool import run_sql  # runs a SELECT on farm.db
from web_tool import web_search  # search with Exa
# the country of each pdf, because an advice from there can be wrong for Tunisia
COUNTRY = {"2002-3217.pdf": "Nevada, USA", "az1021.pdf": "Arizona, USA", "DatePalm_DateGardening.pdf": "Arizona, USA",
           "Red_Palm_Weevil_Factsheet_2024.pdf": "UK"}
current = {"question": "", "seen": set()}  # the question of the user, the chunks and the links already given for it
def new_question(question):
    current["question"] = question
    current["seen"] = set()  # a new question starts with an empty list
# tool 1 : my pdfs. the text between """ is read by the llm to choose the good tool
@tool
def search_documents(query: str) -> str:
    """Search the 4 pdf documents about the date palm (care, offshoots, pollination, pests, red palm weevil).
    The query must be in english. If you search again, you get other passages, never the same ones.
    Returns passages with their file and page."""
    k = TOP_K + len(current["seen"])  # I go further in the list when some chunks are already given
    # the words of the llm, then each sentence of the user alone, because "check the web" in the same search hides the good page
    found = retrieve(query, k=k)
    for sentence in re.split(r"(?<=[.?!])\s+", current["question"].strip()):
        if sentence:  # empty when I test the tool alone
            found += retrieve(sentence, k=k)
    found.sort(key=lambda c: c["score"], reverse=True)  # the best score first
    chunks = []
    for c in found:
        if len(chunks) < TOP_K and c["score"] >= MIN_SCORE and c["id"] not in current["seen"]:
            chunks.append(c)
            current["seen"].add(c["id"])  # never given twice
    # for each chunk : the file with the page, the country, the score and the text
    results = [{"source": f"{c['source']} p.{c['page']}", "country": COUNTRY.get(c["source"], "unknown"), "score": c["score"], "text": c["text"]} for c in chunks]
    # empty is not an error, it means nothing was found. ensure_ascii=False keeps the accents
    return json.dumps({"status": "ok" if results else "empty", "results": results}, ensure_ascii=False)
# tool 2 : my database. the llm writes the query, python checks it
@tool
def query_sql(query: str) -> str:
    """Run one SQLite SELECT query on the database of our farm (varieties, parcels, operations, harvests, costs).
    Use it for numbers, totals and lists about our farm. Read only."""
    result = run_sql(query)  # the controls are in sql_tool.py
    result["source"] = "farm.db"  # to show where the answer comes from
    varieties = {v["id"]: v["name"] for v in run_sql("SELECT id, name FROM varieties")["rows"]}  # number of the variety and its name
    for row in result.get("rows", []):  # no rows after an error
        if "variety_id" in row:
            row["variety"] = varieties.get(row.pop("variety_id"))  # the name replaces the number
    return json.dumps(result, ensure_ascii=False)  # dictionary to text
# tool 3 : the web, for what is not in my pdfs or my database
@tool
def search_web(query: str) -> str:
    """Search the web for recent or external information (news, exports, prices, situation in Tunisia).
    Returns short texts with their links and dates."""
    result = web_search(query)  # links, dates and official or other
    if result["status"] == "ok":
        new = [r for r in result["results"] if r["source"] not in current["seen"]]  # never the same link twice, like the chunks
        current["seen"].update(r["source"] for r in new)
        result = {"status": "ok" if new else "empty", "results": new}  # empty : nothing new, the agent must stop or change
    return json.dumps(result, ensure_ascii=False)
all_tools = [search_documents, query_sql, search_web]  # the agent gets this list
# small test without the llm
if __name__ == "__main__":
    for t in all_tools:
        print(t.name, t.args)  # what the llm will see : the name and the arguments
    print(search_documents.invoke({"query": "best time to remove offshoots"})[:300])  # only the start, it's long
    print(query_sql.invoke({"query": "SELECT COUNT(*) AS parcels FROM parcels"}))  # I have 8 parcels