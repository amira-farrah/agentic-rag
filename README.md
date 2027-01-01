# Agentic RAG for a date palm farm

Amira Farrah, 5ème année Génie Informatique DS, Groupe Anglo. Mini-project of the module Prompt Engineering & Agentic IA, done alone.

Demo video: https://youtu.be/eoseQaHBqA4

This is an assistant for a date palm grower in the south of Tunisia. You ask a question and it chooses where to search: in 4 PDFs about the date palm, in the database of the farm, or on the web. The data of the farm is invented, but the names of the regions and the varieties are real.

![My page with one question answered by the two architectures](interface.png)

## How it works

Take this question: "Which of our parcels are in Kebili, and when should palms be fertilized?" The agent sees that it needs 2 sources. It writes an SQL query to find the parcels, then it searches the PDFs for the fertilizer. It writes an answer with the source of each fact. After that, a second LLM call (the critic) checks the answer and can ask for a correction. Here the PDFs come from 2 different guides, so one more agent compares them and says if they agree and if the advice is good for Tunisia.

I made two versions. In the single agent, one agent has the 3 tools and sees everything. In the multi-agent, an orchestrator gives tasks to 3 agents (PDFs, farm, web), and each one sends back a short report. The model, the tools and the critic are the same, so I can compare the two.

## Installation

I used Python 3.12 on Windows, in PowerShell.

```
git clone https://github.com/amira-farrah/agentic-rag.git
cd agentic-rag
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

The installation can take 10 minutes or more, because of PyTorch.

You need 2 API keys: one from Groq for the LLM (https://console.groq.com) and one from Exa for the web search (https://exa.ai). Create a file named `.env` in the folder and write them like this:

```
GROQ_API_KEY=your_key
EXA_API_KEY=your_key
```

Then create the index of the PDFs and the database:

```
python index.py
python create_db.py
```

`index.py` downloads the embedding model (all-MiniLM-L6-v2) the first time. At the end you must see 133 vectors, and 4 varieties, 8 parcels and 62 operations in the database.

## Run it

```
python web_app.py
```

Open http://localhost:8000. You can choose the single agent, the multi-agent, or compare the two. Some questions to try:

- Which variety did we harvest the most in 2025?
- Which of our parcels are in Kebili, and when should palms be fertilized?
- How long is an adult red palm weevil? Check our documents and the web.

In the terminal, `python agent.py` opens a conversation with the single agent, and `python multi.py` asks 4 questions to the multi-agent.

## Tests and comparison

These commands call the LLM, so they use your Groq and Exa keys:

```
python functional_tests.py
python functional_tests.py multi
python attack_test.py
python mcp_agent.py
```

The first two ask 10 test questions (each source alone, many sources, no result, web broken, attack, memory...) and replace the saved file in `results`. `attack_test.py` gives the agents a false web page with an order inside. `mcp_agent.py` uses the farm database through an MCP server.

These two only read the answers saved in `results`, with no LLM call:

```
python card_value.py
python charts.py
```

To ask the 10 questions of the comparison again, delete the file of the system in `results` first. I used the big model for it:

```
$env:LLM_MODEL="openai/gpt-oss-120b"
python compare.py D
```

## Results

I asked the same 10 questions to 4 systems. A is my old classic RAG, with one search and one answer. The numbers are the mean for one question.

| System | Score | Time | LLM calls | Tokens |
| --- | --- | --- | --- | --- |
| A, classic RAG | 40% | 0.7 s | 1 | 960 |
| B, single agent with the PDFs only | 60% | 2.9 s | 4.4 | 7,984 |
| C, multi-agent | 85% | 4.7 s | 7.6 | 10,499 |
| D, single agent with the 3 sources | 95% | 3.1 s | 4.7 | 8,788 |

![Score of the 4 systems by type of question](graphs/1_quality.png)

The single agent has the best score, and it costs less than the multi-agent. But on the easy questions about the PDFs, my old RAG has the same score with about 9 times fewer tokens.

In the 10 functional tests, the single agent has 10/10 after my corrections and the multi-agent has 8/10. In one failed test the multi-agent forgot to ask the web agent. In the other one the web was broken, and it said that it found no news when it should say that the web was not available.

## Files

- `ingest.py`, `index.py`, `rag.py`: my classic RAG
- `schema.sql`, `create_db.py`, `farm.db`: the database of the farm
- `tools.py`, `sql_tool.py`, `web_tool.py`: the 3 tools
- `agent.py`: the single agent, with the critic and the memory
- `multi.py`: the multi-agent
- `contradiction.py`: the agent that compares the sources
- `guardrails.py`: the controls on the question and on the answer
- `mcp_server.py`, `mcp_agent.py`: the farm database with MCP
- `web_app.py` and the folder `page`: the interface
- `questions.py`, `compare.py`, `scores.py`, `charts.py`: the comparison
- `functional_tests.py`, `attack_test.py`, `card_value.py`, `check_search.py`: the tests

## Limits

10 questions and one run are not a lot, and the same question can give a different answer another time. The critic doesn't see everything: 4 answers of 10 from the single agent have a small detail that is not in the sources. The comparison of the sources can be wrong too, it says too easily that an advice is good for Tunisia. The PDFs come from the USA and the UK.

## The PDFs

- `2002-3217.pdf`: https://naes.agnt.unr.edu/PMS/Pubs/2002-3217.pdf
- `DatePalm_DateGardening.pdf`: https://www.asu.edu/fm/documents/arboretum/DatePalm_DateGardening.pdf
- `Red_Palm_Weevil_Factsheet_2024.pdf`: https://planthealthportal.defra.gov.uk/assets/factsheets/Red_Palm_Weevil_Factsheet_2024.pdf
- `az1021.pdf`: https://www.extension.arizona.edu/sites/default/files/2024-08/az1021.pdf

They are the same PDFs as in my first project, the classic RAG: https://github.com/amira-farrah/mini-projet-rag