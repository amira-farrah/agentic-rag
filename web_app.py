# my interface : the page is in the folder page, this file gives it the answers of my agents
import uvicorn  # runs the server
from starlette.applications import Starlette
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from agent import ask_agent  # my single agent
from guardrails import clean  # normal dashes and brackets, so the page finds the sources
from multi import ask_team  # my multi-agent
def home(request):
    return FileResponse("page/index.html")
def ask(request):  # the page sends the question, the architecture and the number of the conversation
    data = request.query_params
    answer_with = ask_team if data["system"] == "multi" else ask_agent
    result = answer_with(data["question"], data["thread"])
    result["answer"] = clean(result["answer"])
    return JSONResponse(result)
app = Starlette(routes=[
    Route("/", home),
    Route("/ask", ask),
    Mount("/data", StaticFiles(directory="data")),  # my pdfs, to open a source at the good page
    Mount("/page", StaticFiles(directory="page")),  # the css and the js
])
if __name__ == "__main__":
    print("open http://localhost:8000")
    uvicorn.run(app, port=8000, log_level="warning")  # only my laptop can open it
