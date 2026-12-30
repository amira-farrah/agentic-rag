# what does my contradiction agent add ? I read the saved answers, no new llm call
import json
for system in ["C", "D"]:
    results = json.load(open(f"results/{system}.json", encoding="utf-8"))
    print("\nsystem", system)
    for number, r in results.items():
        if r["card"]:  # only when 2 different sources were found
            print(number, "|", r["card"]["verdict"], "| Tunisia :", r["card"]["tunisia"])
# the best example : the exports of dates, with my single agent
r = json.load(open("results/D.json", encoding="utf-8"))["W1"]
print("\nquestion :", r["question"])
print("without my agent :", r["answer"])
print("with my agent :", r["card"]["verdict"], "|", r["card"]["why"])
