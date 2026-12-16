<div align="center">
 
# 🗄️ Chat with SQL Database — AI Agent
 
**Ask questions about a database in plain English. The AI agent writes the SQL, runs it safely, and explains the answer.**
 
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://chat-with-sql-agent.streamlit.app/)
 
**🚀 [Try the live demo](https://chat-with-sql-agent.streamlit.app/)**
 
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-1.x-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Groq](https://img.shields.io/badge/Groq-GPT--OSS--20B-F55036?style=for-the-badge&logoColor=white)](https://groq.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
 
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.x-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)
[![uv](https://img.shields.io/badge/uv-Package%20Manager-DE5FE9?style=for-the-badge&logo=uv&logoColor=white)](https://docs.astral.sh/uv/)
 
</div>
 
---
 
## 📖 Overview
 
Most company data lives in SQL databases, but not everyone who needs it can write SQL. This project is an **AI agent that acts as a bridge**: you ask a question in plain English, and the agent explores the database, writes the right SQL query, runs it, and answers in plain language.
 
The app supports two databases:
 
- 🗃️ **SQLite** — a bundled sample database (`student.db`), ready to use in the live demo
- 🐬 **MySQL** — connect to your own MySQL server when running the app locally
 
Every answer comes with a **"SQL queries run"** panel showing the exact SQL the agent executed, so results can always be checked.
 
---
 
## ✨ Features
 
- 💬 **Natural-language questions** — no SQL knowledge needed
- 🤖 **Autonomous SQL agent** — lists tables, reads the schema, writes, checks and runs queries on its own
- 🔄 **Two database backends** — SQLite (bundled) and MySQL (your own server)
- 🔒 **Read-only by design** — three layers of protection against changing data (see [Safety Design](#-safety-design))
- 🗄️ **Transparent results** — an expandable panel shows every SQL query that was run
- ⚡ **Streaming answers** — the response appears word by word as it is generated
- 🧠 **Chat memory** — follow-up questions keep the context of the conversation
- 🛡️ **Graceful error handling** — wrong connection details show a clear message instead of crashing the app
- 🔑 **Bring your own key** — the Groq API key is entered in the sidebar as a password field
 
---
 
## 🏗️ How It Works
 
```mermaid
flowchart LR
    U[❓ Question in plain English] --> A[🤖 SQL Agent<br/>gpt-oss-20b on Groq]
    A --> T1[sql_db_list_tables<br/>Which tables exist?]
    T1 --> T2[sql_db_schema<br/>What columns do they have?]
    T2 --> T3[sql_db_query_checker<br/>Is the SQL correct?]
    T3 --> T4[sql_db_query<br/>Run the query]
    T4 --> DB[(SQLite or MySQL)]
    DB --> A
    A --> R[✅ Answer in plain language<br/>+ 🗄️ SQL queries run panel]
```
 
The agent uses four tools from LangChain's `SQLDatabaseToolkit`, guided by a system prompt that tells it the order to use them:
 
1. **`sql_db_list_tables`** — finds out which tables exist.
2. **`sql_db_schema`** — reads the columns and sample rows of the relevant tables.
3. **`sql_db_query_checker`** — asks the LLM to double-check the SQL before running it.
4. **`sql_db_query`** — runs the query and returns the results.
 
The agent can repeat steps (for example, fix a query that returned an error) before writing the final answer.
 
---
 
## 🔒 Safety Design
 
Letting an AI write SQL against a real database needs guardrails. This project uses **three independent layers**, so no single failure can change the data:
 
| Layer | How it works | Protects against |
|---|---|---|
| **1. System prompt** | The agent is instructed never to run `INSERT`, `UPDATE`, `DELETE` or `DROP` statements | The model choosing to modify data |
| **2. Read-only SQLite connection** | The bundled database is opened with `mode=ro`, so SQLite itself rejects any write | Writes to the demo database, even if the prompt is ignored |
| **3. Read-only MySQL user** *(recommended)* | Connect with a MySQL user that only has `SELECT` permission | Writes to your own database, enforced by MySQL |
 
In addition, every query the agent runs is shown in the **"SQL queries run"** panel, so a person can always verify what happened.
 
---
 
## 🛠️ Tech Stack
 
| Layer | Technology |
|---|---|
| **Agent framework** | [LangChain](https://www.langchain.com/) `create_agent` (LangGraph-based) |
| **SQL tools** | LangChain `SQLDatabaseToolkit` and `SQLDatabase` (`langchain-community`) |
| **LLM** | [Groq](https://groq.com/) — `openai/gpt-oss-20b` |
| **Database connection** | [SQLAlchemy](https://www.sqlalchemy.org/) |
| **Databases** | [SQLite](https://www.sqlite.org/) (bundled), [MySQL](https://www.mysql.com/) via `mysql-connector-python` |
| **Frontend** | [Streamlit](https://streamlit.io/) chat components and `st.write_stream` |
| **Environment** | [uv](https://docs.astral.sh/uv/), Python 3.10+ |
 
---
 
## 🗃️ Sample Database
 
The bundled `student.db` contains one table, **`STUDENT`**:
 
| Column | Type | Description |
|---|---|---|
| `NAME` | VARCHAR(25) | Student name |
| `CLASS` | VARCHAR(25) | Course, e.g. *Data Science* or *DevOps* |
| `SECTION` | VARCHAR(25) | Section, e.g. *A*, *B* or *C* |
| `MARKS` | INT | Marks scored |
 
---
 
## 📁 Project Structure
 
```
chat-with-sql-agent/
├── app.py              # Streamlit app — database connection, SQL agent and chat UI
├── student.db          # Sample SQLite database used by the live demo
├── pyproject.toml      # Project metadata and dependencies (uv)
├── uv.lock             # Locked dependency versions
├── requirements.txt    # Dependencies for pip users
├── src/chat_sql/       # Package scaffold created by uv
└── README.md
```
 
---
 
## 🚀 Getting Started
 
### Prerequisites
 
- Python **3.10+**
- A free **[Groq API key](https://console.groq.com/keys)**
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (recommended) or pip
- *(Optional)* A local **MySQL server** to use the MySQL option
 
### 1. Clone the repository
 
```bash
git clone https://github.com/Aditya-Kadam-304/chat-with-sql-agent.git
cd chat-with-sql-agent
```
 
### 2. Install dependencies
 
**With uv (recommended):**
 
```bash
uv sync
```
 
**Or with pip:**
 
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
 
pip install -r requirements.txt
```
 
### 3. Run the app
 
```bash
uv run streamlit run app.py
# or, with an activated venv:
streamlit run app.py
```
 
The app opens at **http://localhost:8501**.
 
### 4. Start chatting
 
1. Choose a database in the sidebar (SQLite is selected by default).
2. Enter your **Groq API key**.
3. Ask a question.
 
---
 
## 🐬 Using Your Own MySQL Database (local only)
 
The MySQL option works when the app runs **on your own computer**, next to your MySQL server.
 
### 1. Create a sample database
 
In MySQL Workbench (or any MySQL client), run:
 
```sql
CREATE DATABASE IF NOT EXISTS student_db;
USE student_db;
 
CREATE TABLE IF NOT EXISTS STUDENT (
    NAME    VARCHAR(25),
    CLASS   VARCHAR(25),
    SECTION VARCHAR(25),
    MARKS   INT
);
 
INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES
('Krish',     'Data Science',     'A', 90),
('Darius',    'Data Science',     'B', 100),
('Sudhanshu', 'DevOps',           'C', 86),
('Vikash',    'DevOps',           'A', 50),
('Dipesh',    'DevOps',           'A', 35),
('Aditya',    'Data Science',     'A', 95),
('Meera',     'Machine Learning', 'B', 78),
('Rohan',     'Machine Learning', 'C', 64);
```
 
### 2. Create a read-only user (recommended)
 
```sql
CREATE USER 'app_reader'@'localhost' IDENTIFIED BY 'choose_a_password';
GRANT SELECT ON student_db.* TO 'app_reader'@'localhost';
FLUSH PRIVILEGES;
```
 
### 3. Connect in the app
 
Select **"Connect to your MySQL Database"** in the sidebar and enter:
 
| Field | Value |
|---|---|
| MySQL Host | `localhost` |
| MySQL User | `app_reader` (or `root`) |
| MySQL password | your password |
| MySQL database | `student_db` |
 
> ⚠️ In the **live demo**, `localhost` refers to Streamlit's server, not your computer, so a local MySQL server cannot be reached. Use the SQLite option there, or a MySQL server that is reachable over the internet.
 
---
 
## 💡 Example Questions
 
Try these in the **[live app](https://chat-with-sql-agent.streamlit.app/)** or locally:
 
| Question | What the agent does |
|---|---|
| *How many students are there?* | Counts the rows with `COUNT(*)` |
| *Which student has the highest marks?* | Sorts by `MARKS` and takes the top row |
| *What is the average marks in each class?* | Groups by `CLASS` with `AVG(MARKS)` |
| *List all students in section A* | Filters with `WHERE SECTION = 'A'` |
| *Who scored below 50?* | Filters with `WHERE MARKS < 50` |
 
Open the **🗄️ SQL queries run** panel under each answer to see the exact SQL.
 
---
 
## ⚙️ Configuration
 
| Setting | Default | Where in `app.py` |
|---|---|---|
| LLM model | `openai/gpt-oss-20b` | `ChatGroq(model_name=...)` |
| Rows returned per query | at most 10 (unless asked) | `system_prompt` |
| Database cache time | 2 hours | `@st.cache_resource(ttl="2h")` |
| SQLite file | `student.db` | `configure_db()` |
 
---
 
## ⚠️ Limitations
 
- **MySQL works locally only** in the current setup; the live demo uses SQLite.
- Chat history is stored in memory and is cleared when the page is refreshed.
- The agent can occasionally write an incorrect query for ambiguous questions — the "SQL queries run" panel makes this easy to spot.
- The live demo is hosted on Streamlit Community Cloud and may take a few seconds to wake up if it hasn't been used recently.
- The live demo requires your own **[Groq API key](https://console.groq.com/keys)** (free to create); Groq's free tier has rate limits.
 
---
 
## 🗺️ Roadmap
 
- [x] Deploy to Streamlit Community Cloud
- [x] Stream answers word by word
- [ ] Support a cloud-hosted MySQL or PostgreSQL database in the live demo
- [ ] Show query results as a table alongside the text answer
- [ ] Add an evaluation set of questions with expected answers
 
---
 
## 👤 Author
 
**Aditya Kadam**
 
[![GitHub](https://img.shields.io/badge/GitHub-Aditya--Kadam--304-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Aditya-Kadam-304)
 
<div align="center">
 
⭐ If you found this project useful, consider giving it a star!
 
</div>
 