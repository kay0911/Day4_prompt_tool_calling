import streamlit as st
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# Set up page configurations first
st.set_page_config(
    page_title="VinUni AI20k Research Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Reconfigure encoding for Windows if needed
if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from env_loader import load_lab_env
from providers import make_provider
from tools import TOOL_FUNCTIONS, load_tool_declarations, to_openai_tools
from chat import execute_tool_call, assistant_tool_message, tool_results_message, trim_history

# Load environment keys
load_lab_env(ROOT)

# Premium Custom CSS
st.markdown("""
<style>
    /* Dark Theme Core Accents */
    .stApp {
        background-color: #0E1117;
        color: #E2E8F0;
        font-family: 'Inter', -apple-system, sans-serif;
    }
    
    /* Glowing Title Accents */
    .glow-text {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    /* Custom User Chat Bubbles */
    .user-bubble {
        background-color: #2563EB;
        color: white;
        padding: 0.8rem 1.2rem;
        border-radius: 1.2rem 1.2rem 0 1.2rem;
        margin: 0.5rem 0;
        display: inline-block;
        max-width: 80%;
        float: right;
        box-shadow: 0 4px 15px rgba(37, 99, 235, 0.2);
    }
    
    /* Custom Assistant Chat Bubbles */
    .assistant-bubble {
        background-color: #1E293B;
        color: #E2E8F0;
        padding: 0.8rem 1.2rem;
        border-radius: 1.2rem 1.2rem 1.2rem 0;
        margin: 0.5rem 0;
        display: inline-block;
        max-width: 80%;
        float: left;
        border: 1px solid #334155;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
    }
    
    /* Chat Container Clears */
    .chat-container {
        width: 100%;
        display: inline-block;
        margin: 0.2rem 0;
    }
    
    /* Glowing status box for tools */
    .tool-box {
        background-color: #111827;
        border-left: 4px solid #10B981;
        padding: 0.7rem 1rem;
        border-radius: 4px;
        font-family: 'Courier New', Courier, monospace;
        font-size: 0.85rem;
        margin: 0.4rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE SETUP -----------------
if "history" not in st.session_state:
    st.session_state.history = []  # format: [{"role": "user"/"assistant", "content": "..."}]
if "raw_messages" not in st.session_state:
    st.session_state.raw_messages = []  # exact payload sent to the LLM
if "awaiting_confirmation" not in st.session_state:
    st.session_state.awaiting_confirmation = False
if "confirmation_payload" not in st.session_state:
    st.session_state.confirmation_payload = None  # Stores details of confirmation context

# ----------------- SIDEBAR CONFIG -----------------
st.sidebar.markdown("<h2 class='glow-text'>Configuration</h2>", unsafe_allow_html=True)

provider_option = st.sidebar.selectbox(
    "Select Model Provider",
    ["openrouter", "openai", "anthropic", "gemini"],
    index=0
)

# API Key preflight check
api_keys = {
    "openrouter": "OPENROUTER_API_KEY",
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "gemini": "GEMINI_API_KEY"
}
key_env_var = api_keys[provider_option]
has_key = os.getenv(key_env_var) is not None

if has_key:
    st.sidebar.success(f"🔑 {key_env_var} found!")
else:
    st.sidebar.error(f"❌ {key_env_var} missing!")

# Model override input
model_input = st.sidebar.text_input(
    "Custom Model (Optional)",
    placeholder="e.g. openai/gpt-4o-mini"
)

# Additional parameters
temp_input = st.sidebar.slider("Temperature", 0.0, 1.0, 0.0, 0.1)
max_rounds = st.sidebar.slider("Max Tool Rounds", 1, 6, 4, 1)

if st.sidebar.button("Clear Chat History", type="secondary"):
    st.session_state.history = []
    st.session_state.raw_messages = []
    st.session_state.awaiting_confirmation = False
    st.session_state.confirmation_payload = None
    st.rerun()

# ----------------- MAIN TITLE -----------------
st.markdown("<h1 class='glow-text'>VinUni AI20k Research Agent</h1>", unsafe_allow_html=True)
st.caption("Giao diện tương tác cao cấp tương thích với Agent tối ưu hóa v3.")

# ----------------- RENDERING BUBBLES -----------------
for turn in st.session_state.history:
    role = turn["role"]
    content = turn["content"]
    
    if role == "user":
        st.markdown(
            f"<div class='chat-container'><div class='user-bubble'>🧑‍💻 <b>You:</b><br>{content}</div></div>", 
            unsafe_allow_html=True
        )
    else:
        # Check if the content has tool call logs inside it
        if "TOOL_LOGS:" in content:
            parts = content.split("TOOL_LOGS:")
            text_part = parts[0]
            logs_part = parts[1]
            
            st.markdown(
                f"<div class='chat-container'><div class='assistant-bubble'>🤖 <b>Agent:</b><br>{text_part}</div></div>", 
                unsafe_allow_html=True
            )
            try:
                logs = json.loads(logs_part)
                for log in logs:
                    with st.expander(f"🔧 Called tool: {log['name']}", expanded=False):
                        st.json(log['args'])
                        st.info("Output Preview:")
                        st.code(json.dumps(log.get('result', {}), ensure_ascii=False, indent=2), language="json")
            except Exception:
                pass
        else:
            st.markdown(
                f"<div class='chat-container'><div class='assistant-bubble'>🤖 <b>Agent:</b><br>{content}</div></div>", 
                unsafe_allow_html=True
            )

# ----------------- BUTTON-CLICK TELEGRAM CONFIRMATION -----------------
if st.session_state.awaiting_confirmation:
    st.warning("⚠️ **Agent is waiting for your confirmation to post/send to Telegram!**")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("👍 Yes, Approve & Send", use_container_width=True, type="primary"):
            st.session_state.history.append({"role": "user", "content": "Có, đăng đi bạn"})
            st.session_state.awaiting_confirmation = False
            # Trigger process automatically
            st.session_state.trigger_query = "Có, đăng đi bạn"
            st.rerun()
    with col2:
        if st.button("👎 No, Cancel Action", use_container_width=True):
            st.session_state.history.append({"role": "user", "content": "Không, đừng gửi nhé"})
            st.session_state.awaiting_confirmation = False
            # Trigger process automatically
            st.session_state.trigger_query = "Không, đừng gửi nhé"
            st.rerun()

# ----------------- CHAT INPUT HANDLING -----------------
trigger_query = None
if "trigger_query" in st.session_state:
    trigger_query = st.session_state.trigger_query
    del st.session_state.trigger_query

user_query = st.chat_input("Ask the research agent...")

if user_query or trigger_query:
    query_text = trigger_query if trigger_query else user_query
    
    if not trigger_query:
        st.session_state.history.append({"role": "user", "content": query_text})
        st.markdown(
            f"<div class='chat-container'><div class='user-bubble'>🧑‍💻 <b>You:</b><br>{query_text}</div></div>", 
            unsafe_allow_html=True
        )
    
    # ----------------- LAUNCH AGENT LOOP -----------------
    # Load system prompt
    system_prompt_path = ROOT / "artifacts" / "system_prompt.md"
    system_prompt = system_prompt_path.read_text(encoding="utf-8")
    
    # Load tool specs
    tools_path = ROOT / "artifacts" / "tools.yaml"
    tool_declarations = load_tool_declarations(tools_path)
    openai_tools = to_openai_tools(tool_declarations)
    
    # Build messages payload
    history_window = 5
    messages = [
        {"role": "system", "content": system_prompt},
        *trim_history(st.session_state.raw_messages, history_window),
        {"role": "user", "content": query_text}
    ]
    
    # Instantiate provider
    try:
        provider = make_provider(provider_option)
        model_name = model_input if model_input else None
        
        # We manually step through the tool execution rounds to show premium live spinners!
        working_messages = list(messages)
        rounds_tool_logs = []
        assistant_final_response = ""
        is_waiting = False
        
        with st.spinner("🤖 Agent is thinking..."):
            for round_idx in range(1, max_rounds + 1):
                response = provider.complete(working_messages, openai_tools, model=model_name, temperature=temp_input)
                calls = response.tool_calls
                
                if not calls:
                    assistant_final_response = response.text or ""
                    break
                
                # Show glowing tools expanders
                working_messages.append(assistant_tool_message(response.text, calls))
                non_clarification_events = []
                
                for call in calls:
                    # Visual loader for tool execution
                    with st.status(f"🔧 Running: `{call.name}`...", state="running") as status:
                        st.write("Arguments:")
                        st.json(call.args)
                        
                        # Executing the tool
                        event = execute_tool_call(call)
                        result = event.get("result", {})
                        
                        status.write("Output:")
                        status.code(json.dumps(result, ensure_ascii=False, indent=2), language="json")
                        status.update(label=f"✔ Completed: `{call.name}`", state="complete")
                    
                    rounds_tool_logs.append({
                        "name": call.name,
                        "args": call.args,
                        "result": result
                    })
                    
                    # Detect clarify / confirmation boundary
                    if isinstance(result, dict) and result.get("awaiting_user"):
                        assistant_final_response = result.get("question") or call.args.get("question") or "Bạn vui lòng xác nhận nhé."
                        is_waiting = True
                        
                        # Setup quick-confirm state
                        st.session_state.awaiting_confirmation = True
                        st.session_state.confirmation_payload = {
                            "tool": call.name,
                            "args": call.args
                        }
                        break
                
                if is_waiting:
                    break
                    
                working_messages.append(tool_results_message(non_clarification_events))
        
        # Display assistant response
        st.markdown(
            f"<div class='chat-container'><div class='assistant-bubble'>🤖 <b>Agent:</b><br>{assistant_final_response}</div></div>", 
            unsafe_allow_html=True
        )
        
        # Save to history & raw
        st.session_state.raw_messages.append({"role": "user", "content": query_text})
        
        # Package tool execution logs inside the history so it re-renders beautifully
        full_content = assistant_final_response
        if rounds_tool_logs:
            full_content += "TOOL_LOGS:" + json.dumps(rounds_tool_logs, ensure_ascii=False)
            
        st.session_state.history.append({"role": "assistant", "content": full_content})
        st.session_state.raw_messages.append({"role": "assistant", "content": assistant_final_response})
        
        # Refresh page for clean bubble alignment
        st.rerun()
        
    except Exception as e:
        st.error(f"❌ Error during execution: {type(e).__name__}: {str(e)}")
        st.info("Ensure the selected model is configured with a valid API key in your `.env`.")
