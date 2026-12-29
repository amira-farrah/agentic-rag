import json  # to send the results to the llm as text
from langchain.tools import tool  # like in TP3
from rag import retrieve, MIN_SCORE  # my old retriever and its minimum score
from sql_tool import run_sql  # runs a SELECT on farm.db
from web_tool import web_search  # search with Exa
# tool 1 : my pdfs. the text between """ is read by the llm to choose the good tool
@tool
def search_documents(query: str) -> str:
    """Search the 4 pdf documents about the date palm (care, offshoots, pollination, pests, red palm weevil).
    The query must be in english. Returns passages with their file and page."""
    chunks = [c for c in retrieve(query) if c["score"] >= MIN_SCORE]  # I keep only the chunks close to the question
    # for each chunk : the file with the page, the score and the text
    results = [{"source": f"{c['source']} p.{c['page']}", "score": c["score"], "text": c["text"]} for c in chunks]
    # empty is not an error, it means nothing was found. ensure_ascii=False keeps the accents
    return json.dumps({"status": "ok" if results else "empty", "results": results}, ensure_ascii=False)
# tool 2 : my database. the llm writes the query, python checks it
@tool
def query_sql(query: str) -> str:
    """Run one SQLite SELECT query on the database of our farm (varieties, parcels, operations, harvests, costs).
    Use it for numbers, totals and lists about our farm. Read only."""
    result = run_sql(query)  # the controls are in sql_tool.py
    result["source"] = "farm.db"  # to show where the answer comes from
    return json.dumps(result, ensure_ascii=False)  # dictionary to text
# tool 3 : the web, for what is not in my pdfs or my database
@tool
def search_web(query: str) -> str:
    """Search the web for recent or external information (news, exports, prices, situation in Tunisia).
    Returns short texts with their links and dates."""
    return json.dumps(web_search(query), ensure_ascii=False)  # links, dates and official or other
all_tools = [search_documents, query_sql, search_web]  # the agent gets this list
# small test without the llm
if __name__ == "__main__":
    for t in all_tools:
        print(t.name, t.args)  # what the llm will see : the name and the arguments
    print(search_documents.invoke({"query": "best time to remove offshoots"})[:300])  # only the start, it's long
    print(query_sql.invoke({"query": "SELECT COUNT(*) AS parcels FROM parcels"}))  # I have 8 parcels