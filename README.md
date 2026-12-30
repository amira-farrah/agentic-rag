# Agentic RAG for a date palm farm

Mini-projet Agentic IA, Amira Farrah, 5ème année Génie Informatique DS, Groupe Anglo

It's an assistant for a date palm farm in the south of Tunisia. It chooses alone where to search : in 4 pdfs about the date palm, in the database of the farm, or on the web. Then a critic checks the answer. The data of the farm is invented.

It is the next step of my classic RAG : https://github.com/amira-farrah/mini-projet-rag

## Installation

I used Python 3.12 on Windows.

    git clone https://github.com/amira-farrah/agentic-rag.git
    cd agentic-rag
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt

Create a file `.env` in the folder with your 2 keys (Groq for the LLM, Exa for the web search) :

    GROQ_API_KEY=your_key
    EXA_API_KEY=your_key

Then create the index of the pdfs and the database :

    python index.py
    python create_db.py

The first run downloads the embedding model, so it takes a little time.

## Run it

    python web_app.py

Open http://localhost:8000 and ask a question. You can choose the single agent, the multi-agent, or compare the two.

It also works in the terminal with `python agent.py` (single agent) and `python multi.py` (multi-agent, 4 questions).

## Tests and comparison

    python functional_tests.py
    python functional_tests.py multi
    python attack_test.py
    python card_value.py
    python mcp_agent.py
    python charts.py

My answers are already saved in the folder `results`, so `card_value.py` and `charts.py` make no LLM call.

To ask the 10 questions again to one system, delete its file in `results` first. I used the big model for the comparison (PowerShell) :

    $env:LLM_MODEL="openai/gpt-oss-120b"
    python compare.py D

A is my classic RAG, B the agent with the pdfs only, C the multi-agent and D the single agent.

## The files

* `ingest.py`, `index.py`, `rag.py` : my classic RAG (pdfs, chunks, Chroma, answer)
* `schema.sql`, `create_db.py`, `farm.db` : the database, 3 tables
* `sql_tool.py`, `web_tool.py`, `tools.py` : the 3 tools
* `agent.py` : the single agent with LangGraph, the critic and the memory
* `multi.py` : the multi-agent, one orchestrator and 3 agents
* `contradiction.py` : my extra agent, it compares the sources
* `guardrails.py` : the controls on the question and on the answer
* `mcp_server.py`, `mcp_agent.py` : the farm database with MCP
* `web_app.py`, `page` : my interface
* `questions.py`, `compare.py`, `scores.py`, `charts.py` : the comparison
* `functional_tests.py`, `attack_test.py`, `card_value.py`, `check_search.py` : the tests
