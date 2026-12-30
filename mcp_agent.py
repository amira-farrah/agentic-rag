# my single agent with the farm database behind MCP
# the agent doesn't open farm.db anymore, it asks the MCP server
import asyncio  # the MCP client is asynchronous
import sys  # to start the server with the same python (venv)
from langchain.tools import tool
from mcp import Client, StdioServerParameters
from agent import ask_agent, build_graph, show  # the same graph as before
from tools import search_documents, search_web
SERVER = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])
async def call_server(query):  # starts the server, sends the query and reads the answer
    async with Client(SERVER) as client:
        result = await client.call_tool("query_farm", {"query": query})
        return result.content[0].text
async def discover():  # what a client sees when it doesn't know my server
    async with Client(SERVER) as client:
        for t in (await client.list_tools()).tools:
            print("tool :", t.name, "|", t.description)
        for r in (await client.list_resources()).resources:
            print("resource :", r.uri, "|", r.description)
@tool("query_sql")  # the same name as my old tool, so the prompt of the agent doesn't change
def query_sql_mcp(query: str) -> str:
    """Run one SQLite SELECT query on the database of our farm (varieties, parcels, operations, harvests, costs).
    Use it for numbers, totals and lists about our farm. Read only."""
    return asyncio.run(call_server(query))
mcp_graph = build_graph([search_documents, query_sql_mcp, search_web])  # only the SQL tool is different
if __name__ == "__main__":
    asyncio.run(discover())
    # without the llm : a good query, then a query that wants to delete
    for query in ["SELECT COUNT(*) AS parcels FROM parcels", "DELETE FROM operations"]:
        print("\nquery :", query, "\nresult :", asyncio.run(call_server(query)))
    # with the agent
    question = "Which parcel has the most palms?"
    show(question, ask_agent(question, "mcp", mcp_graph))