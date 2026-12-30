import json  # to save the answers
import os  # to check the files
import sys  # to read the letter from the terminal
import time  # for the pauses and the seconds
from agent import ask_agent, docs_graph, graph, LLM_DOWN  # my agents
from multi import ask_team  # my multi-agent
from questions import QUESTIONS  # the same 10 questions for all the systems
from rag import ask, LLM_MODEL  # my old rag
PAUSE = 20  # seconds between 2 questions, groq has a limit per minute
def run_agent(r):  # r is the result of my single agent or of my multi-agent
    if r["answer"] == LLM_DOWN:
        raise RuntimeError("groq not available")  # not saved, so it is asked again at the next run
    r["sources"] = list(dict.fromkeys(s for t in r["trace"] for s in t["sources"]))  # each source only one time
    return r
# A : old rag, B : agent with only the pdfs, C : multi-agent, D : agent with the 3 sources. each question is a new conversation
SYSTEMS = {"A": ask, "B": lambda q: run_agent(ask_agent(q, "B" + q, docs_graph)),
           "C": lambda q: run_agent(ask_team(q, "C" + q)), "D": lambda q: run_agent(ask_agent(q, "D" + q, graph))}
def run(system):  # asks all the questions to one system
    os.makedirs("results", exist_ok=True)  # folder for the answers
    path = f"results/{system}.json"  # one file per system
    results = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}  # answers already saved
    for q in QUESTIONS:
        if q["id"] in results:   # already done, don't use a call again
            continue
        start = time.time()  # to measure the time, the agent gives it without the pauses
        try:
            r = SYSTEMS[system](q["question"])  # the system answers
        except Exception as e:
            print(q["id"], "error :", type(e).__name__, str(e)[:90])
            break  # stop here, I run it again later and it continues
        # all I need for the comparison : answer, sources, calls, tokens and time
        results[q["id"]] = {"question": q["question"], "answer": r["answer"], "sources": r["sources"], "model": LLM_MODEL,
                            "llm_calls": r["llm_calls"], "tokens_in": r["tokens_in"], "tokens_out": r["tokens_out"],
                            "seconds": r.get("seconds") or round(time.time() - start, 1), "date": time.strftime("%Y-%m-%d %H:%M"),
                            "trace": r.get("trace"), "reviews": r.get("reviews"), "card": r.get("card")}
        # saved after each question, so nothing is lost after an error
        with open(path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(q["id"], "done |", results[q["id"]]["seconds"], "s |", r["answer"][:80].replace("\n", " "))
        time.sleep(PAUSE)
    print(system, ":", len(results), "/", len(QUESTIONS), "questions saved")
if __name__ == "__main__":
    run(sys.argv[1])  # the letter of the system, like : python compare.py A