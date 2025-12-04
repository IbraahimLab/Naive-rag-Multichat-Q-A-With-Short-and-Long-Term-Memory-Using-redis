# import streamlit as st
# import os
# import time
# from dotenv import load_dotenv

# from langchain_community.document_loaders import PyPDFLoader
# from langchain_chroma import Chroma
# from langchain_classic.chains import create_retrieval_chain
# from langchain_classic.chains.combine_documents import create_stuff_documents_chain
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_groq import ChatGroq
# from langchain_core.runnables.history import RunnableWithMessageHistory
# from langchain_core.chat_history import InMemoryChatMessageHistory
# from langchain_community.chat_message_histories import RedisChatMessageHistory
# from langchain_core.messages import HumanMessage, AIMessage

# load_dotenv()

# st.set_page_config(layout="wide")
# st.title("🧠 Multi-Chat RAG Q&A with Groq + Chroma + Memory")
# st.markdown("---")

# # --- Configuration ---
# PDF_PATH = "how to write ml paper.pdf"
# REDIS_URL = "redis://localhost:6379/0"

# # --- LLM Setup ---
# @st.cache_resource
# def setup_llm():
#     return ChatGroq(
#         model="moonshotai/kimi-k2-instruct-0905",
#         temperature=0.6,
#     )

# # --- PDF & Vectorstore Setup ---
# @st.cache_resource
# def load_and_process_data():
#     if not os.path.exists(PDF_PATH):
#         st.error(f"PDF not found at '{PDF_PATH}'. Please place it in the same directory.")
#         return None
#     loader = PyPDFLoader(PDF_PATH)
#     data = loader.load()
#     text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
#     docs = text_splitter.split_documents(data)
#     embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
#     vectorstore = Chroma.from_documents(documents=docs, embedding=embeddings)
#     retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 5})
#     return retriever

# llm = setup_llm()
# retriever = load_and_process_data()
# if retriever is None:
#     st.stop()

# # --- Multi-Chat Session Management ---
# if "chat_sessions" not in st.session_state:
#     st.session_state.chat_sessions = {}  # key=session_id, value=messages list
# if "current_session_id" not in st.session_state:
#     st.session_state.current_session_id = None

# # Sidebar to select chat
# st.sidebar.title("Chat Sessions")
# chat_list = list(st.session_state.chat_sessions.keys())
# chat_list.append("➕ Start New Chat")
# selected_chat = st.sidebar.selectbox("Select chat", chat_list)

# if selected_chat == "➕ Start New Chat":
#     new_session_id = f"chat_{int(time.time())}"
#     st.session_state.chat_sessions[new_session_id] = []
#     st.session_state.current_session_id = new_session_id
# else:
#     st.session_state.current_session_id = selected_chat

# CURRENT_SESSION = st.session_state.current_session_id

# # --- Load long-term memory for the current session ---
# long_term_history = RedisChatMessageHistory(url=REDIS_URL, session_id=CURRENT_SESSION, ttl=None)

# # --- Load previous messages (long-term) if session is empty
# if CURRENT_SESSION not in st.session_state or not st.session_state.chat_sessions[CURRENT_SESSION]:
#     st.session_state.messages = []
#     for msg in long_term_history.messages:  # list of HumanMessage / AIMessage
#         if isinstance(msg, HumanMessage):
#             role = "user"
#             content = msg.content
#         elif isinstance(msg, AIMessage):
#             role = "assistant"
#             content = msg.content
#         else:
#             continue
#         st.session_state.messages.append({"role": role, "content": content})
# else:
#     st.session_state.messages = st.session_state.chat_sessions[CURRENT_SESSION]

# # --- Function to get history for RunnableWithMessageHistory ---
# @st.cache_resource
# def get_session_history_store(llm_instance):
#     def get_history(session_id: str) -> RedisChatMessageHistory:
#         return RedisChatMessageHistory(url=REDIS_URL, session_id=session_id, ttl=None)
#     return get_history

# get_history = get_session_history_store(llm)

# # --- Prompt Template ---
# system_prompt_template = """
# You are a professional assistant specializing in the document provided. 
# Always produce well-structured, clear, and readable output.

# **CONVERSATION HISTORY:**
# {chat_history}

# **CONTEXT:**
# {context}
# """

# prompt = ChatPromptTemplate.from_messages([
#     ("system", system_prompt_template),
#     ("user", "{input}")
# ])

# # --- RAG Chain Setup ---
# document_chain = create_stuff_documents_chain(llm, prompt)
# retrieval_chain = create_retrieval_chain(retriever, document_chain)
# conversational_rag_chain = RunnableWithMessageHistory(
#     retrieval_chain,
#     get_history,
#     input_messages_key="input",
#     history_messages_key="chat_history", 
# )

# # --- Display chat messages ---
# for message in st.session_state.messages:
#     with st.chat_message(message["role"]):
#         st.markdown(message["content"])

# # --- User input ---
# query = st.chat_input("Ask me anything about the document:")
# if query:
#     # Add user message to short-term memory
#     st.session_state.messages.append({"role": "user", "content": query})
#     st.session_state.chat_sessions[CURRENT_SESSION] = st.session_state.messages.copy()
#     with st.chat_message("user"):
#         st.markdown(query)

#     # Get assistant response
#     with st.chat_message("assistant"):
#         with st.spinner("Thinking and retrieving context..."):
#             config = {"configurable": {"session_id": CURRENT_SESSION}}
#             response = conversational_rag_chain.invoke({"input": query}, config=config)
#             answer = response.get("answer") or response.get("output") or "I don't know"

#             # Add assistant response to short-term memory
#             st.session_state.messages.append({"role": "assistant", "content": answer})
#             st.session_state.chat_sessions[CURRENT_SESSION] = st.session_state.messages.copy()
#             st.markdown(answer)

#             # Save messages to long-term memory
#             long_term_history.add_user_message(query)
#             long_term_history.add_ai_message(answer)










# import streamlit as st
# import os
# import time
# import uuid
# from dotenv import load_dotenv

# from langchain_community.document_loaders import PyPDFLoader
# from langchain_chroma import Chroma
# from langchain_classic.chains import create_retrieval_chain
# from langchain_classic.chains.combine_documents import create_stuff_documents_chain
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_groq import ChatGroq
# from langchain_core.runnables.history import RunnableWithMessageHistory
# from langchain_community.chat_message_histories import RedisChatMessageHistory
# from langchain_core.messages import HumanMessage, AIMessage

# # Optional: using redis-py to list existing Redis keys (used safely)
# import redis as redis_py

# load_dotenv()

# # -------------------------------------------------------------------
# # STREAMLIT SETUP
# # -------------------------------------------------------------------
# st.set_page_config(layout="wide")
# st.title("🧠 Multi-Chat RAG Q&A — Proper Memory Router")
# st.markdown("---")

# PDF_PATH = "how to write ml paper.pdf"
# REDIS_URL = "redis://localhost:6379/0"

# # -------------------------------------------------------------------
# # LLM
# # -------------------------------------------------------------------
# @st.cache_resource
# def setup_llm():
#     return ChatGroq(
#         model="moonshotai/kimi-k2-instruct-0905",
#         temperature=0.6,
#     )

# llm = setup_llm()

# # -------------------------------------------------------------------
# # PDF + VECTORSTORE
# # -------------------------------------------------------------------
# @st.cache_resource
# def load_and_process_data():
#     if not os.path.exists(PDF_PATH):
#         st.error(f"PDF not found at '{PDF_PATH}'. Place it in the same folder.")
#         return None
#     loader = PyPDFLoader(PDF_PATH)
#     data = loader.load()
#     splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
#     docs = splitter.split_documents(data)
#     embeddings = HuggingFaceEmbeddings(
#         model_name="sentence-transformers/all-MiniLM-L6-v2"
#     )
#     vectorstore = Chroma.from_documents(documents=docs, embedding=embeddings)
#     return vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 5})

# retriever = load_and_process_data()
# if retriever is None:
#     st.stop()

# # -------------------------------------------------------------------
# # Helper: discover existing session IDs in Redis (safe, non-fatal)
# # -------------------------------------------------------------------
# def discover_redis_sessions(redis_url: str):
#     try:
#         client = redis_py.from_url(redis_url, decode_responses=True)
#         keys = client.keys("message_store:*")
#         session_ids = [k.split("message_store:",1)[1] for k in keys]
#         return session_ids
#     except Exception:
#         # If Redis not available or network error, return empty list
#         return []

# # -------------------------------------------------------------------
# # MULTI-CHAT SESSION MANAGEMENT (clean router)
# # -------------------------------------------------------------------
# # persistent in-memory registry for this browser session only
# if "chat_sessions" not in st.session_state:
#     # each entry: session_id -> {"messages": [...], "loaded_from_redis": bool, "meta": {...}}
#     st.session_state.chat_sessions = {}

# if "current_session_id" not in st.session_state:
#     st.session_state.current_session_id = None

# # Build sidebar list:
# # 1) local sessions (created this runtime)
# local_sessions = list(st.session_state.chat_sessions.keys())
# # 2) sessions that exist in Redis from previous runs
# redis_sessions = discover_redis_sessions(REDIS_URL)
# # merge, preserving uniqueness and order (local first)
# combined = local_sessions + [s for s in redis_sessions if s not in local_sessions]

# # Add friendly label for start-new
# session_list_for_ui = combined + ["➕ Start New Chat"]
# st.sidebar.title("Chat Sessions")
# selected = st.sidebar.selectbox("Select chat", session_list_for_ui)

# # -------------------------------------------------------------------
# # SESSION SELECTION & CREATION (Memory Router)
# # -------------------------------------------------------------------
# if selected == "➕ Start New Chat":
#     # Create a true new session with a UUID (guarantees uniqueness)
#     new_id = f"chat_{uuid.uuid4().hex[:12]}"
#     # register a fresh session entry; mark not loaded from Redis
#     st.session_state.chat_sessions[new_id] = {"messages": [], "loaded_from_redis": False, "meta": {"created": int(time.time())}}
#     st.session_state.current_session_id = new_id
# else:
#     # selected is an existing session id (either local or discovered in Redis)
#     st.session_state.current_session_id = selected
#     # ensure registry entry exists
#     if selected not in st.session_state.chat_sessions:
#         st.session_state.chat_sessions[selected] = {"messages": [], "loaded_from_redis": False, "meta": {"created": None}}

# CURRENT_SESSION = st.session_state.current_session_id
# session_entry = st.session_state.chat_sessions[CURRENT_SESSION]

# # -------------------------------------------------------------------
# # LOAD LONG-TERM MEMORY FROM REDIS ONLY WHEN USER SELECTS AN EXISTING SESSION
# # (and only once per runtime for that session)
# # -------------------------------------------------------------------
# # Decide whether Redis has data for this session (safe check)
# def redis_has_data(redis_url: str, session_id: str) -> bool:
#     try:
#         client = redis_py.from_url(redis_url, decode_responses=True)
#         return client.exists(f"message_store:{session_id}") == 1
#     except Exception:
#         return False

# # Only load from Redis if:
# # - the session entry hasn't been loaded yet in this runtime, AND
# # - Redis actually has stored messages for that session, AND
# # - the session was not created right now (i.e., it was discovered)
# if (not session_entry["loaded_from_redis"]) and redis_has_data(REDIS_URL, CURRENT_SESSION) and session_entry["meta"].get("created") is None:
#     # instantiate RedisChatMessageHistory and load messages
#     redis_history = RedisChatMessageHistory(url=REDIS_URL, session_id=CURRENT_SESSION, ttl=None)
#     loaded = []
#     for msg in redis_history.messages:
#         if isinstance(msg, HumanMessage):
#             loaded.append({"role": "user", "content": msg.content})
#         elif isinstance(msg, AIMessage):
#             loaded.append({"role": "assistant", "content": msg.content})
#     session_entry["messages"] = loaded
#     session_entry["loaded_from_redis"] = True

# # Ensure messages list exists
# if "messages" not in session_entry:
#     session_entry["messages"] = []

# # Expose current short-term messages for UI convenience
# st.session_state.messages = session_entry["messages"]

# # -------------------------------------------------------------------
# # RAG CHAIN
# # -------------------------------------------------------------------
# system_prompt = """
# You are a professional assistant specialising in the document.
# Use context + conversation history to produce clear, structured responses.

# CONVERSATION HISTORY:
# {chat_history}

# CONTEXT:
# {context}
# """

# prompt = ChatPromptTemplate.from_messages([
#     ("system", system_prompt),
#     ("user", "{input}")
# ])

# document_chain = create_stuff_documents_chain(llm, prompt)
# retrieval_chain = create_retrieval_chain(retriever, document_chain)

# @st.cache_resource
# def get_history_store(_llm):
#     def get_store(session_id: str):
#         return RedisChatMessageHistory(
#             url=REDIS_URL, session_id=session_id, ttl=None
#         )
#     return get_store

# history_store = get_history_store(llm)

# rag_chain = RunnableWithMessageHistory(
#     retrieval_chain,
#     history_store,
#     input_messages_key="input",
#     history_messages_key="chat_history",
# )

# # -------------------------------------------------------------------
# # DISPLAY CURRENT CHAT (short-term)
# # -------------------------------------------------------------------
# for msg in st.session_state.messages:
#     with st.chat_message(msg["role"]):
#         st.markdown(msg["content"])

# # -------------------------------------------------------------------
# # USER INPUT HANDLING
# # -------------------------------------------------------------------
# query = st.chat_input("Ask something about the document...")

# if query:
#     # Add user message to short-term memory
#     st.session_state.messages.append({"role": "user", "content": query})
#     # persist short-term view in registry
#     st.session_state.chat_sessions[CURRENT_SESSION]["messages"] = st.session_state.messages.copy()

#     with st.chat_message("user"):
#         st.markdown(query)

#     # Call RAG
#     with st.chat_message("assistant"):
#         with st.spinner("Thinking..."):
#             config = {"configurable": {"session_id": CURRENT_SESSION}}
#             result = rag_chain.invoke({"input": query}, config=config)
#             answer = result.get("answer") or result.get("output") or "I’m not sure."

#             # Add assistant response to short-term memory
#             st.session_state.messages.append({"role": "assistant", "content": answer})
#             st.session_state.chat_sessions[CURRENT_SESSION]["messages"] = st.session_state.messages.copy()

#             st.markdown(answer)

#             # Save to long-term memory (create Redis history lazily)
#             try:
#                 redis_history = RedisChatMessageHistory(url=REDIS_URL, session_id=CURRENT_SESSION, ttl=None)
#                 redis_history.add_user_message(query)
#                 redis_history.add_ai_message(answer)
#                 # mark loaded_from_redis True so next selection knows it's persisted
#                 st.session_state.chat_sessions[CURRENT_SESSION]["loaded_from_redis"] = True
#                 # ensure metadata persists which marks this as an existing session
#                 if st.session_state.chat_sessions[CURRENT_SESSION]["meta"].get("created") is None:
#                     st.session_state.chat_sessions[CURRENT_SESSION]["meta"]["created"] = int(time.time())
#             except Exception:
#                 # Non-fatal: if Redis unavailable, continue gracefully
#                 pass




import streamlit as st
import os
import time
import uuid
from dotenv import load_dotenv

# LangChain components for RAG and Chat History
from langchain_community.document_loaders import PyPDFLoader
from langchain_chroma import Chroma
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage

# Optional: using redis-py to list existing Redis keys
import redis as redis_py

load_dotenv()

# -------------------------------------------------------------------
# CONFIGURATION
# -------------------------------------------------------------------
st.set_page_config(layout="wide")
st.title("🧠 Multi-Chat RAG Q&A — Robust Memory Router")
st.markdown("---")

PDF_PATH = "how to write ml paper.pdf"
REDIS_URL = "redis://localhost:6379/0"

# -------------------------------------------------------------------
# LLM SETUP
# -------------------------------------------------------------------
@st.cache_resource
def setup_llm():
    """Initializes and caches the ChatGroq model."""
    return ChatGroq(
        model="moonshotai/kimi-k2-instruct-0905",
        temperature=0.6,
    )

llm = setup_llm()

# -------------------------------------------------------------------
# PDF + VECTORSTORE SETUP
# -------------------------------------------------------------------
@st.cache_resource
def load_and_process_data():
    """Loads PDF, chunks documents, creates embeddings, and initializes the vector store."""
    if not os.path.exists(PDF_PATH):
        st.error(f"PDF not found at '{PDF_PATH}'. Place it in the same folder.")
        return None
    loader = PyPDFLoader(PDF_PATH)
    data = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    docs = splitter.split_documents(data)
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    vectorstore = Chroma.from_documents(documents=docs, embedding=embeddings)
    return vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 5})

retriever = load_and_process_data()
if retriever is None:
    st.stop()

# -------------------------------------------------------------------
# Helper Functions for Redis
# -------------------------------------------------------------------
def discover_redis_sessions(redis_url: str):
    """Safely checks Redis for existing session keys."""
    try:
        client = redis_py.from_url(redis_url, decode_responses=True)
        keys = client.keys("message_store:*")
        session_ids = [k.split("message_store:",1)[1] for k in keys]
        return session_ids
    except Exception:
        return []

def redis_has_data(redis_url: str, session_id: str) -> bool:
    """Checks if a session ID key exists in Redis."""
    try:
        client = redis_py.from_url(redis_url, decode_responses=True)
        return client.exists(f"message_store:{session_id}") == 1
    except Exception:
        return False

# -------------------------------------------------------------------
# Helper function to create a new chat session (FIXED: REMOVED st.rerun())
# -------------------------------------------------------------------
def create_new_chat_session():
    """Creates a fresh, unique session ID and sets it as current.
    NOTE: Rely on the automatic rerun triggered by the state change."""
    new_id = f"chat_{uuid.uuid4().hex[:12]}"
    
    # 1. Register the new empty session
    st.session_state.chat_sessions[new_id] = {"messages": [], "loaded_from_redis": False, "meta": {"created": int(time.time())}}
    
    # 2. Set the current active session ID
    st.session_state.current_session_id = new_id
    
    # 3. Force the selectbox widget to display the new ID
    # This change to st.session_state is enough to trigger the necessary rerun.
    st.session_state.chat_selector = new_id

# -------------------------------------------------------------------
# Helper function to delete a session (UI + Redis)
# -------------------------------------------------------------------
def delete_session(session_id: str, redis_url: str):
    """Deletes a chat session from st.session_state and Redis."""
    if session_id in st.session_state.chat_sessions:
        del st.session_state.chat_sessions[session_id]
        
    # Attempt to delete the key from Redis
    try:
        client = redis_py.from_url(redis_url, decode_responses=True)
        # The key stored in Redis is formatted as "message_store:{session_id}"
        client.delete(f"message_store:{session_id}")
        st.success(f"Chat **{session_id}** deleted from UI and Redis.")
    except Exception as e:
        st.warning(f"Chat removed from UI, but failed to delete key from Redis: {e}")

    # Set the current session to None to force a clean slate and redraw
    st.session_state.current_session_id = None
    st.session_state.chat_selector = None
    st.rerun()
    
# -------------------------------------------------------------------
# MULTI-CHAT SESSION MANAGEMENT (Robust Router)
# -------------------------------------------------------------------
if "chat_sessions" not in st.session_state:
    st.session_state.chat_sessions = {}
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "chat_selector" not in st.session_state:
    st.session_state.chat_selector = None

st.sidebar.title("Chat Sessions")

# 1. Prepare session list for UI
local_sessions = list(st.session_state.chat_sessions.keys())
redis_sessions = discover_redis_sessions(REDIS_URL)
combined_sessions = local_sessions + [s for s in redis_sessions if s not in local_sessions]
session_list_for_ui = ["<-- Select a Chat -->"] + combined_sessions

# 2. Add 'Start New Chat' button
st.sidebar.button("➕ Start New Chat", on_click=create_new_chat_session)

# 3. Use columns to align the selectbox and delete button
col1, col2 = st.sidebar.columns([4, 1])

# 4. Determine default index for selectbox
try:
    default_index = session_list_for_ui.index(st.session_state.current_session_id) if st.session_state.current_session_id else 0
except ValueError:
    default_index = 0

# 5. Selectbox widget with key
selected_ui_value = col1.selectbox(
    "Open an existing chat", 
    session_list_for_ui,
    index=default_index,
    key="chat_selector", 
    label_visibility="collapsed" # Hide label for better alignment
)

# 6. Delete Button Logic
if selected_ui_value != "<-- Select a Chat -->":
    # Show the delete button only when a valid chat is selected
    col2.button(
        "🗑️",
        key=f"delete_btn_{selected_ui_value}", # Unique key for the button
        help=f"Delete session: {selected_ui_value}",
        on_click=delete_session,
        args=(selected_ui_value, REDIS_URL), # Pass session ID and URL to the delete function
    )

# --- SESSION ROUTING LOGIC ---

# Check if the user selected the placeholder or if no session is active
if selected_ui_value == "<-- Select a Chat -->" or selected_ui_value is None:
    st.session_state.current_session_id = None
    st.session_state.messages = []
    st.markdown("### 👆 Please select a chat session from the sidebar or click 'Start New Chat'.")
    st.stop()

# If a valid session ID is selected:
st.session_state.current_session_id = selected_ui_value
CURRENT_SESSION = st.session_state.current_session_id

# Ensure registry entry exists for discovered Redis sessions
if CURRENT_SESSION not in st.session_state.chat_sessions:
    st.session_state.chat_sessions[CURRENT_SESSION] = {"messages": [], "loaded_from_redis": False, "meta": {"created": None}}

session_entry = st.session_state.chat_sessions[CURRENT_SESSION]


# --- LOAD LONG-TERM MEMORY FROM REDIS ---
if (not session_entry["loaded_from_redis"]) and redis_has_data(REDIS_URL, CURRENT_SESSION):
    
    redis_history = RedisChatMessageHistory(url=REDIS_URL, session_id=CURRENT_SESSION, ttl=None)
    loaded = []
    # Load messages from Redis and convert them to the Streamlit format
    for msg in redis_history.messages:
        if isinstance(msg, HumanMessage):
            loaded.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            loaded.append({"role": "assistant", "content": msg.content})
    
    session_entry["messages"] = loaded
    session_entry["loaded_from_redis"] = True

# Expose current short-term messages for UI convenience
st.session_state.messages = session_entry["messages"]

# -------------------------------------------------------------------
# RAG CHAIN SETUP (LangChain)
# -------------------------------------------------------------------
system_prompt = """
You are a professional assistant specialising in the document.
Use context + conversation history to produce clear, structured responses.

CONVERSATION HISTORY:
{chat_history}

CONTEXT:
{context}
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("user", "{input}")
])

document_chain = create_stuff_documents_chain(llm, prompt)
retrieval_chain = create_retrieval_chain(retriever, document_chain)

@st.cache_resource
def get_history_store(_llm):
    """Returns a function that creates a RedisChatMessageHistory instance."""
    def get_store(session_id: str):
        return RedisChatMessageHistory(
            url=REDIS_URL, session_id=session_id, ttl=None
        )
    return get_store

# LangChain uses this wrapper to automatically manage history during `invoke`
rag_chain = RunnableWithMessageHistory(
    retrieval_chain,
    get_history_store(llm), # This is the history store factory
    input_messages_key="input",
    history_messages_key="chat_history",
)

# -------------------------------------------------------------------
# DISPLAY CURRENT CHAT
# -------------------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -------------------------------------------------------------------
# USER INPUT HANDLING
# -------------------------------------------------------------------
# Disable chat input if no session is active (placeholder selected)
query = st.chat_input("Ask something about the document...", disabled=not CURRENT_SESSION)

if query and CURRENT_SESSION:
    # 1. Add user message to short-term memory (for immediate display)
    st.session_state.messages.append({"role": "user", "content": query})
    st.session_state.chat_sessions[CURRENT_SESSION]["messages"] = st.session_state.messages.copy()

    with st.chat_message("user"):
        st.markdown(query)

    # 2. Call RAG (LangChain automatically saves Q/A to Redis)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            config = {"configurable": {"session_id": CURRENT_SESSION}}
            result = rag_chain.invoke({"input": query}, config=config)
            answer = result.get("answer") or result.get("output") or "I’m not sure."

            # 3. Add assistant response to short-term memory
            st.session_state.messages.append({"role": "assistant", "content": answer})
            st.session_state.chat_sessions[CURRENT_SESSION]["messages"] = st.session_state.messages.copy()

            st.markdown(answer)

            # 4. Update session metadata to reflect its persisted status (it's now in Redis)
            st.session_state.chat_sessions[CURRENT_SESSION]["loaded_from_redis"] = True
            if st.session_state.chat_sessions[CURRENT_SESSION]["meta"].get("created") is None:
                st.session_state.chat_sessions[CURRENT_SESSION]["meta"]["created"] = int(time.time())