# reads the 4 result files and my scores, prints the means and draws the graphs of the comparison
import json  # to read the results
import os  # to create the folder
import matplotlib.pyplot as plt  # to draw
from matplotlib.colors import ListedColormap  # my 3 colors for the scores
from scores import NOT_IN_SOURCES, QUESTION_IDS, SCORES
NAMES = {"A": "A\nclassic RAG", "B": "B\nagent, pdfs only", "C": "C\nmulti-agent", "D": "D\nsingle agent"}
DOCS = QUESTION_IDS[:4]  # D1 to D4 : the answer is only in the pdfs, so A and B can be compared
OTHERS = QUESTION_IDS[4:]  # the farm, the web, or many sources
MEASURES = {"seconds": "Time (s)", "llm_calls": "LLM calls", "tokens_in": "Input tokens", "tokens_out": "Output tokens"}
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#666666"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
                     "axes.edgecolor": "#c2c2c2", "xtick.color": GREY, "ytick.color": GREY, "ytick.left": False, "xtick.bottom": False})
results = {s: json.load(open(f"results/{s}.json", encoding="utf-8")) for s in SCORES}  # A, B, C and D
def mean(system, measure, ids):  # mean of one measure for some questions
    return sum(results[system][i][measure] for i in ids) / len(ids)
def quality(system, ids):  # my scores in percent
    return 100 * sum(SCORES[system][QUESTION_IDS.index(i)] for i in ids) / len(ids)
def write_values(ax, bars, form):  # the number on each bar
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), form.format(b.get_height()), ha="center", va="bottom")
def save(fig, name):
    os.makedirs("graphs", exist_ok=True)
    fig.tight_layout()
    fig.savefig(f"graphs/{name}.png", dpi=160)
    plt.close(fig)
    print("saved : graphs/" + name + ".png")
def draw_quality():
    # 2 groups of questions, because A and B don't have the farm and the web
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for move, ids, color, label in [(-0.17, DOCS, BLUE, "documents only (4 questions)"), (0.17, OTHERS, ORANGE, "farm, web or many sources (6 questions)")]:
        bars = ax.bar([i + move for i in range(4)], [quality(s, ids) for s in SCORES], width=0.3, color=color, label=label)
        write_values(ax, bars, "{:.0f}%")
    ax.set_xticks(range(4), [NAMES[s] for s in SCORES])
    ax.set_yticks([])  # the numbers are on the bars
    ax.set_ylim(0, 115)
    ax.set_title("Score of the answers, in % of the points", loc="left", pad=30)
    ax.legend(frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(0, 1))
    save(fig, "1_quality")
def draw_costs(systems, ids, title, name):
    # one small graph for each measure, because they don't have the same unit
    fig, axes = plt.subplots(2, 2, figsize=(9, 6))
    for ax, (measure, label) in zip(axes.flat, MEASURES.items()):
        bars = ax.bar([NAMES[s] for s in systems], [mean(s, measure, ids) for s in systems], width=0.4, color=BLUE)
        write_values(ax, bars, "{:.1f}" if measure in ("seconds", "llm_calls") else "{:,.0f}")
        ax.set_title(label, loc="left", fontsize=11)
        ax.set_yticks([])
        ax.margins(y=0.15)  # place for the numbers
        ax.set_xlim(-0.6, len(systems) - 0.4)
    fig.suptitle(title, x=0.02, ha="left")
    save(fig, name)
def draw_questions():
    # one square per question : dark = good, light = a part, white = no answer
    fig, ax = plt.subplots(figsize=(9, 3))
    ax.imshow(list(SCORES.values()), cmap=ListedColormap(["#f4f4f4", "#9dc8f7", BLUE]), aspect="auto")
    for y, system in enumerate(SCORES):
        for x, score in enumerate(SCORES[system]):
            ax.text(x, y, f"{score:g}", ha="center", va="center", color="white" if score == 1 else "#191919")
    ax.set_xticks(range(10), QUESTION_IDS)
    ax.set_yticks(range(4), [NAMES[s].replace("\n", " : ") for s in SCORES])
    ax.set_xticks([x - 0.5 for x in range(1, 10)], minor=True)  # white lines between the squares
    ax.set_yticks([y - 0.5 for y in range(1, 4)], minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    ax.spines["bottom"].set_visible(False)
    ax.set_title("Score of each question : 1 good, 0.5 a part, 0 no answer", loc="left")
    save(fig, "4_questions")
def draw_balance():
    # quality and cost on the same graph : the best place is up and on the left
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for s in SCORES:
        x, y = mean(s, "tokens_in", QUESTION_IDS) + mean(s, "tokens_out", QUESTION_IDS), quality(s, QUESTION_IDS)
        ax.scatter(x, y, s=90, color=BLUE)
        ax.annotate(NAMES[s].replace("\n", " : ") + f" ({y:.0f}%)", (x, y), xytext=(9, 0), textcoords="offset points", va="center")
    ax.set_xlim(0, 14000)
    ax.set_ylim(0, 110)
    ax.grid(color="#e7e7e7", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Mean tokens for one question (input + output)", color=GREY)
    ax.set_ylabel("Score (%)", color=GREY)
    ax.set_title("Quality and cost, 10 questions", loc="left")
    save(fig, "5_balance")
if __name__ == "__main__":
    for title, systems, ids in [("4 documents questions, same source", "AB", DOCS), ("10 questions", "ABCD", QUESTION_IDS)]:
        print("\n" + title)
        for s in systems:
            answered = [i for i in ids if SCORES[s][QUESTION_IDS.index(i)] > 0]  # an empty answer can't invent
            wrong = [i for i in NOT_IN_SOURCES[s] if i in ids]
            print(s, "| score", f"{quality(s, ids):.0f}%", "|", " | ".join(f"{m} {mean(s, m, ids):.1f}" for m in MEASURES),
                  "| something not in the sources :", len(wrong), "/", len(answered), "answers")
    draw_quality()
    draw_costs("AB", DOCS, "Same source : mean cost for one question, D1 to D4", "2_costs_documents")
    draw_costs("ABCD", QUESTION_IDS, "Mean cost for one question, 10 questions", "3_costs_all")
    draw_questions()
    draw_balance()