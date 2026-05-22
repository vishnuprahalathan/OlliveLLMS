import streamlit as st
import time
from services import api

st.set_page_config(page_title="OlliveLLMOps", page_icon="🫒", layout="wide")

# --- Seamless UI CSS ---
st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .block-container {
            padding-top: 2rem;
            padding-bottom: 0rem;
        }
    </style>
""", unsafe_allow_html=True)

# --- State Initialization ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_conversation_id" not in st.session_state:
    st.session_state.current_conversation_id = None

# --- Sidebar ---
with st.sidebar:
    st.title("🫒 OlliveLLMOps")
    st.markdown("A lightweight, token-efficient LLMOps platform.")
    
    st.subheader("Provider Settings")
    provider = st.selectbox("Provider", ["gemini", "ollama"])
    
    # Model selection based on provider
    if provider == "gemini":
        model = st.selectbox("Model", ["gemini-2.0-flash", "gemini-2.0-flash-lite"])
    else:
        model = st.selectbox("Model", ["llama3", "mistral", "phi3"])
        
    st.divider()
    
    # Dashboard stats
    st.subheader("Observability Quick Stats")
    stats = api.get_logs_summary()
    col1, col2 = st.columns(2)
    col1.metric("Requests", stats.get("recent_requests", 0))
    col2.metric("Avg Latency", f"{stats.get('avg_latency_ms', 0):.0f}ms")
    st.metric("Recent Tokens", stats.get("total_tokens_recently", 0))
    st.markdown("[Open Grafana Dashboard](http://localhost:3000)")
    
    st.divider()
    
    # History
    st.subheader("History")
    if st.button("New Chat", use_container_width=True):
        st.session_state.current_conversation_id = None
        st.session_state.messages = []
        st.rerun()
        
    conversations = api.get_conversations()
    for conv in conversations:
        col_title, col_del = st.columns([4, 1])
        if col_title.button(conv["title"][:20], key=f"conv_{conv['id']}", use_container_width=True):
            history = api.get_conversation_history(conv["id"])
            if history:
                st.session_state.current_conversation_id = history["id"]
                st.session_state.messages = history["messages"]
            st.rerun()
        if col_del.button("X", key=f"del_{conv['id']}"):
            if api.delete_conversation(conv["id"]):
                if st.session_state.current_conversation_id == conv["id"]:
                    st.session_state.current_conversation_id = None
                    st.session_state.messages = []
                st.rerun()

# --- Main Chat UI ---
st.title("Chat")

# Display messages
for msg in st.session_state.messages:
    # Handle dict vs object access depending on if it came from API or local state
    role = msg["role"] if isinstance(msg, dict) else msg.role
    content = msg["content"] if isinstance(msg, dict) else msg.content
    with st.chat_message(role):
        st.markdown(content)

if "cancel_generation" not in st.session_state:
    st.session_state.cancel_generation = False

# Chat Input
if prompt := st.chat_input("Send a message..."):
    st.session_state.cancel_generation = False
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        stop_btn_placeholder = st.empty()
        
        full_response = ""
        
        if stop_btn_placeholder.button("Stop", key="stop_btn"):
            st.session_state.cancel_generation = True
            
        try:
            stream = api.stream_chat(
                message=prompt, 
                provider=provider, 
                model=model, 
                conversation_id=st.session_state.current_conversation_id
            )
            
            for chunk in stream:
                if st.session_state.cancel_generation:
                    break

                if not chunk:
                    continue

                if chunk.startswith("__ERROR__:"):
                    # Show an error message and stop streaming
                    err = chunk.split(":", 1)[1]
                    message_placeholder.markdown("")
                    st.error(f"Failed to generate response: {err}")
                    full_response = ""
                    break

                if chunk.startswith("__CONV_ID__:"):
                    st.session_state.current_conversation_id = chunk.split(":", 1)[1].strip()
                    continue

                full_response += chunk
                message_placeholder.markdown(full_response + "▌")
                
            message_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            stop_btn_placeholder.empty() # Remove button when done
            
        except Exception as e:
            st.error(f"Failed to generate response: {e}")
