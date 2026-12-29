# problem of test 1 : the size of the weevil is in the pdf p.5, but this page was not found
from rag import retrieve  # my old retriever
# my question, and the words the agent used
TESTS = ["How long is an adult red palm weevil?", "red palm weevil adult length"]
for question in TESTS:
    print("\nquestion :", question)
    chunks = retrieve(question, k=40)  # 40 and not 4, to see how far the good chunk is
    for rank, c in enumerate(chunks, start=1):
        good = "35 mm long" in c["text"]  # the chunk with the real answer
        if rank <= 6 or good:  # the first ones, and the good one
            print(rank, "|", c["score"], "|", c["source"], "p." + str(c["page"]), "|", "ANSWER IS HERE" if good else c["text"][:60])
        if good:
            print(c["text"])  # to understand why its score is low
    if not any("35 mm long" in c["text"] for c in chunks):
        print("the good chunk is not in the first 40")