import json  # to save the answers
import os  # to check the files
import sys  # to read the letter from the terminal
import time  # for the pauses and the seconds
from questions import QUESTIONS  # the same 10 questions for all the systems
from rag import ask, LLM_MODEL  # my old rag
PAUSE = 20  # seconds between 2 questions, groq has a limit per minute
SYSTEMS = {"A": ask}   # B, C and D come later
def run(system):  # asks all the questions to one system
    os.makedirs("results", exist_ok=True)  # folder for the answers
    path = f"results/{system}.json"  # one file per system
    results = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}  # answers already saved
    for q in QUESTIONS:
        if q["id"] in results:   # already done, don't use a call again
            continue
        start = time.time()  # to measure the time
        try:
            r = SYSTEMS[system](q["question"])  # the system answers
        except Exception as e:
            print(q["id"], "error :", type(e).__name__, str(e)[:90])
            break  # stop here, I run it again later and it continues
        # all I need for the comparison : answer, sources, calls, tokens and time
        results[q["id"]] = {"question": q["question"], "answer": r["answer"], "sources": r["sources"], "model": LLM_MODEL,
                            "llm_calls": r["llm_calls"], "tokens_in": r["tokens_in"], "tokens_out": r["tokens_out"],
                            "seconds": round(time.time() - start, 1), "date": time.strftime("%Y-%m-%d %H:%M")}
        # saved after each question, so nothing is lost after an error
        with open(path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(q["id"], "done |", results[q["id"]]["seconds"], "s |", r["answer"][:80].replace("\n", " "))
        time.sleep(PAUSE)
    print(system, ":", len(results), "/", len(QUESTIONS), "questions saved")
if __name__ == "__main__":
    run(sys.argv[1])  # the letter of the system, like : python compare.py A