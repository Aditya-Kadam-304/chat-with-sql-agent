import streamlit as st
from pathlib import Path
import sqlite3
from sqlalchemy import create_engine
from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, AIMessageChunk

st.set_page_config(page_title="LangChain: Chat with SQL DB", page_icon="🦜")
st.title("🦜 LangChain: Chat with SQL DB")

LOCALDB = "USE_LOCALDB"
MYSQL = "USE_MYSQL"

radio_opt = ["Use SQLite 3 Database - student.db", "Connect to your MySQL Database"]
selected_opt = st.sidebar.radio(label="Choose the DB which you want to chat with", options=radio_opt)

if radio_opt.index(selected_opt) == 1:
    db_uri = MYSQL
    st.sidebar.caption(
        "ℹ️ In the online demo, the MySQL server must be reachable over the internet. "
        "'localhost' only works when you run the app on your own computer."
    )
    mysql_host = st.sidebar.text_input("Provide MySQL Host")
    mysql_user = st.sidebar.text_input("MySQL User")
    mysql_password = st.sidebar.text_input("MySQL password", type="password")
    mysql_db = st.sidebar.text_input("MySQL database")
else:
    db_uri = LOCALDB

api_key = st.sidebar.text_input(label="Groq API Key", type="password")

## Stop until the required inputs are filled in
if db_uri == MYSQL and not (mysql_host and mysql_user and mysql_password and mysql_db):
    st.info("Please enter all MySQL connection details in the sidebar.")
    st.stop()

if not api_key:
    st.info("Please add the Groq API key in the sidebar.")
    st.stop()

## LLM model
llm = ChatGroq(groq_api_key=api_key, model_name="openai/gpt-oss-20b")


@st.cache_resource(ttl="2h")
def configure_db(db_uri, mysql_host=None, mysql_user=None, mysql_password=None, mysql_db=None):
    if db_uri == LOCALDB:
        dbfilepath = (Path(__file__).parent / "student.db").absolute()
        creator = lambda: sqlite3.connect(f"file:{dbfilepath}?mode=ro", uri=True)
        return SQLDatabase(create_engine("sqlite:///", creator=creator))
    elif db_uri == MYSQL:
        return SQLDatabase(
            create_engine(f"mysql+mysqlconnector://{mysql_user}:{mysql_password}@{mysql_host}/{mysql_db}")
        )


try:
    if db_uri == MYSQL:
        db = configure_db(db_uri, mysql_host, mysql_user, mysql_password, mysql_db)
    else:
        db = configure_db(db_uri)
except Exception as e:
    st.error(f"Could not connect to the database. Please check your connection details.\n\n{e}")
    st.stop()

## Toolkit and agent
toolkit = SQLDatabaseToolkit(db=db, llm=llm)

system_prompt = f"""You answer questions about a {db.dialect} database.
First call sql_db_list_tables, then sql_db_schema for the relevant tables.
Write a correct {db.dialect} query, check it with sql_db_query_checker, then run it with sql_db_query.
Return at most 10 rows unless the user asks for more.
Never run INSERT, UPDATE, DELETE or DROP statements.
Answer in plain language."""

agent = create_agent(llm, toolkit.get_tools(), system_prompt=system_prompt)

## Chat history
if "messages" not in st.session_state or st.sidebar.button("Clear message history"):
    st.session_state["messages"] = [{"role": "assistant", "content": "How can I help you?"}]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

user_query = st.chat_input(placeholder="Ask anything from the database")

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        queries = []

        def stream_answer():
            for mode, data in agent.stream(
                {"messages": st.session_state.messages},
                stream_mode=["updates", "messages"],
            ):
                if mode == "messages":
                    # Pieces of text as the model writes them
                    chunk, metadata = data
                    if isinstance(chunk, AIMessageChunk) and chunk.content and not chunk.tool_call_chunks:
                        yield chunk.content
                else:
                    # Finished steps: collect the SQL queries the agent ran
                    for node_output in data.values():
                        for m in (node_output or {}).get("messages", []):
                            if isinstance(m, AIMessage):
                                for call in m.tool_calls:
                                    if call["name"] == "sql_db_query":
                                        queries.append(call["args"].get("query", ""))

        response = st.write_stream(stream_answer())
        st.session_state.messages.append({"role": "assistant", "content": response})

        # Show the SQL queries the agent ran
        if queries:
            with st.expander(f"🗄️ SQL queries run ({len(queries)})"):
                for q in queries:
                    st.code(q, language="sql")
