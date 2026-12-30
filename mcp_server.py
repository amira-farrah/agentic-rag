# my MCP server : it gives my SQL tool to other programs, not only to my agent
# MCP is a standard, so any MCP client can use this tool without knowing my code
import json  # the result is sent as text
from mcp.server import MCPServer
from sql_tool import get_schema, run_sql  # the same controls : SELECT only, read only, 20 rows maximum
server = MCPServer("farm")
@server.tool()
def query_farm(query: str) -> str:
    """Run one SQLite SELECT query on the database of our date palm farm. Read only."""
    result = run_sql(query)
    result["source"] = "farm.db"  # to show where the answer comes from
    return json.dumps(result, ensure_ascii=False)
@server.resource("farm://schema")
def schema() -> str:
    """The tables of farm.db, to write good queries."""
    return get_schema()
if __name__ == "__main__":
    server.run()  # stdio : the client starts this file and speaks with it, so no print here