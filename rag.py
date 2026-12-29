import os
import re
import chromadb  # my vector database
from dotenv import load_dotenv
from groq import Groq  # to call the llm
from index import DB_DIR, COLLECTION, get_model  # from my index.py
load_dotenv()
TOP_K = 4  # number of chunks I give to the llm
# 20b to build, 120b for the comparison (LLM_MODEL is set in the terminal)
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
MIN_SCORE = 0.3  # under this score the chunk is not about the question
NO_ANSWER = "I don't have enough information in the documents to answer this question."
model = get_model()  # same embedding model as index.py
client = chromadb.PersistentClient(path=DB_DIR)
collection = client.get_collection(COLLECTION)  # the chunks of my 4 pdfs
# max_retries=0 : 1 call = 1 try, so the number of calls is right
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"), max_retries=0)
PROMPT_TEMPLATE = """You are an assistant about the date palm.
Answer the question using ONLY the context below.
If the answer is not in the context, answer exactly: "{no_answer}"
After each fact, cite the number of the source you used, like [1] or [2].
Context:
{context}
Question: {question}
Answer:"""
def retrieve(question, k=TOP_K):
    # question -> vector, then take the k closest chunks
    q_emb = model.encode([question], normalize_embeddings=True)
    res = collection.query(query_embeddings=q_emb.tolist(), n_results=k)
    chunks = []
    for i in range(len(res["ids"][0])):
        chunks.append({
            "id": res["ids"][0][i],
            "text": res["documents"][0][i],
            "source": res["metadatas"][0][i]["source"],
            "page": res["metadatas"][0][i]["page"],
            # cosine distance -> similarity
            "score": round(1 - res["distances"][0][i], 3)
        })
    return chunks
def build_prompt(question, chunks):
    # each chunk gets a number so the llm can cite it
    context = ""
    for i, c in enumerate(chunks, start=1):
        context += f"[{i}] ({c['source']}, page {c['page']})\n{c['text']}\n\n"
    return PROMPT_TEMPLATE.format(no_answer=NO_ANSWER, context=context, question=question)
def generate_answer(question, chunks):
    prompt = build_prompt(question, chunks)  # question + chunks in one text
    response = groq_client.chat.completions.create(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],  # only one message, no memory here
        temperature=0
    )
    return response
def ask(question, k=TOP_K):
    chunks = retrieve(question, k)  # first search in the pdfs
    # best chunk too far from the question -> no need to call the llm
    if len(chunks) == 0 or chunks[0]["score"] < MIN_SCORE:
        return {"answer": NO_ANSWER, "chunks": chunks, "sources": [],
                "llm_calls": 0, "tokens_in": 0, "tokens_out": 0}
    response = generate_answer(question, chunks)  # then ask the llm
    answer = response.choices[0].message.content
    # keep only the sources the llm really cited, like [1] or 【1】
    numbers = sorted(set(int(n) for n in re.findall(r"[\[【](\d+)", answer)))
    sources = [f"{chunks[n-1]['source']} p.{chunks[n-1]['page']}" for n in numbers if 0 < n <= len(chunks)]
    return {"answer": answer, "chunks": chunks, "sources": sources, "llm_calls": 1,
            "tokens_in": response.usage.prompt_tokens, "tokens_out": response.usage.completion_tokens}  # tokens for the comparison
if __name__ == "__main__":
    question = "Which months are good to take the baby plants off the mother date tree?"
    result = ask(question)
    print("question :", question)
    print("answer :", result["answer"])
    print("sources :", result["sources"])
    print("model :", LLM_MODEL, "| tokens :", result["tokens_in"], "+", result["tokens_out"])