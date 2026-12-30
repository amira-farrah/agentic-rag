# the interface : a chat, the trust card, and the path of the agent for each answer
import uuid  # to give a new number to each conversation
import streamlit as st
from agent import ask_agent
from multi import ask_team
EXAMPLES = ["Which variety did we harvest the most in 2025?", "How long is an adult red palm weevil? Check our documents and the web.",
            "Which of our parcels are in Kebili, and when should palms be fertilized?"]
NAMES = {"search_documents": "pdf", "query_sql": "farm.db", "search_web": "web",
         "ask_documents_agent": "documents agent", "ask_farm_agent": "farm agent", "ask_web_agent": "web agent"}  # easier to read than the names of the functions
st.set_page_config(page_title="Farm assistant", page_icon="🌴")
st.title("🌴 Farm assistant")
st.caption("It searches in 4 pdfs, in the database of the farm and on the web, then it checks its answer")
if "history" not in st.session_state:  # streamlit runs the file again at each click, so I keep the chat here
    st.session_state.history = []
    st.session_state.thread = str(uuid.uuid4())  # the number of the conversation, for the memory of the agent
def new_conversation():
    st.session_state.history = []
    st.session_state.thread = str(uuid.uuid4())  # new number = empty memory
with st.sidebar:
    st.button("New conversation", on_click=new_conversation)
    # the 2 architectures don't have the same memory, so a change starts a new conversation
    system = st.radio("Architecture", ["Single agent", "Multi-agent"], on_change=new_conversation)
    st.subheader("Try a question")
    clicked = None
    for example in EXAMPLES:
        if st.button(example):
            clicked = example
def show_card(card):
    # green if the sources agree, orange if not
    text = f"**Trust card : {card['verdict']}**  \n{card['why']}  \n**Best source :** {card['best']}  \n**Good for Tunisia ?** {card['tunisia']}"
    if card["verdict"].upper().startswith("DISAGREE"):
        st.warning(text)
    elif card["verdict"].upper().startswith("AGREE"):
        st.success(text)
    else:
        st.info(text)
def show_path(r):
    # the trace : what the agent did, what it found and what the critic said
    with st.expander(f"How I found it : {r['llm_calls']} llm calls, {r['tokens_in'] + r['tokens_out']} tokens, {r['seconds']} s"):
        for i, t in enumerate(r["trace"], start=1):
            st.markdown(f"**{i}. {NAMES.get(t['tool'], t['tool'])}** : {t['status']}")
            st.code(t["args"].get("query") or t["args"].get("task") or str(t["args"]), language="sql" if t["tool"] == "query_sql" else None, wrap_lines=True)
            for source in dict.fromkeys(t["sources"]):  # each source only one time
                st.markdown("- " + source)
            if t["error"]:
                st.error(t["error"])
        for review in r["reviews"]:
            st.markdown("**Critic** : " + review)
def show_answer(r):
    st.markdown(r["answer"])
    if r["card"]:
        show_card(r["card"])
    if r["blocked"]:
        st.caption("stopped by the guardrail, no llm call")
    else:
        show_path(r)
for question, r in st.session_state.history:  # the old messages
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        show_answer(r)
question = st.chat_input("Ask about date palms, dates or the farm") or clicked
if question:
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        with st.spinner("I search and I check my answer..."):
            r = (ask_team if system == "Multi-agent" else ask_agent)(question, st.session_state.thread)
        show_answer(r)
    st.session_state.history.append((question, r))