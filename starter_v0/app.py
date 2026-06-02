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

import importlib
# Force reload of tools and chat packages to bypass Python module caching in Streamlit
if "tools" in sys.modules:
    for mod_name in list(sys.modules.keys()):
        if mod_name.startswith("tools."):
            try:
                importlib.reload(sys.modules[mod_name])
            except Exception:
                pass
    try:
        importlib.reload(sys.modules["tools"])
    except Exception:
        pass

if "chat" in sys.modules:
    try:
        importlib.reload(sys.modules["chat"])
    except Exception:
        pass

from tools import TOOL_FUNCTIONS, load_tool_declarations, to_openai_tools
from chat import execute_tool_call, assistant_tool_message, tool_results_message, trim_history


# Load environment keys
load_lab_env(ROOT)

# Premium Light Theme Chat + Deep Teal Sidebar Custom CSS
st.markdown("""
<style>
    /* CACHE_BUSTER_V6_FORCE_BOTTOM_RIGHT_TEAL */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&family=Fira+Code:wght@400;500;700&display=swap');

    /* Global Reset & Base Theme: Pure Light Theme! */
    .stApp {
        background-color: #F8FAFC;
        color: #0F172A;
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    }
    
    /* Typography & Headings */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -0.01em;
        color: #0F172A !important;
    }

    /* Scrollbars */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #F1F5F9;
    }
    ::-webkit-scrollbar-thumb {
        background: #CBD5E1;
        border-radius: 6px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #94A3B8;
    }

    /* Sidebar Custom Styling (Beautiful Deep Teal) */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #09333F 0%, #03151B 100%) !important;
        border-right: 2px solid rgba(23, 84, 102, 0.4) !important;
    }
    
    /* Style everything inside the sidebar as white text by default */
    [data-testid="stSidebar"] *, [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span {
        color: #F8FAFC !important;
    }
    
    /* Select Model Provider override (Force black text inside selectbox container & dropdown) */
    [data-testid="stSidebar"] div[data-baseweb="select"] *,
    [data-testid="stSidebar"] div[data-baseweb="select"] span,
    [data-testid="stSidebar"] div[data-baseweb="select"] div {
        color: #0F172A !important;
    }
    
    /* Text Inputs in sidebar should have black text on white background */
    [data-testid="stSidebar"] input {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border-radius: 8px !important;
    }

    /* Sidebar Brand */
    .sidebar-brand {
        text-align: center;
        padding: 1.5rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 1.5rem;
    }
    
    .sidebar-brand-title {
        font-size: 1.8rem;
        font-weight: 800;
        color: #FFFFFF !important;
        letter-spacing: -0.02em;
        text-shadow: 0 0 10px rgba(32, 130, 157, 0.5);
    }
    
    .sidebar-brand-subtitle {
        font-size: 0.75rem;
        letter-spacing: 0.2em;
        color: #94A3B8 !important;
        font-weight: 700;
        text-transform: uppercase;
        margin-top: 0.2rem;
    }

    /* Sidebar Cards */
    .sidebar-card {
        background: rgba(9, 51, 63, 0.6);
        border: 1px solid rgba(32, 130, 157, 0.3);
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 1.2rem;
    }
    
    .sidebar-card-title {
        font-size: 0.8rem;
        font-weight: 700;
        color: #26C6DA !important;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Main Content Headings & Title */
    .header-container {
        padding: 2rem 0 1rem 0;
        margin-bottom: 1.5rem;
        border-bottom: 1.5px solid #E2E8F0;
    }
    
    .glow-title {
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(135deg, #09333F 0%, #175466 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.1rem;
        letter-spacing: -0.02em;
    }
    
    .glow-subtitle {
        color: #64748B !important;
        font-size: 0.95rem;
        font-weight: 400;
    }

    /* Chat container and items */
    .chat-container {
        width: 100%;
        margin: 1rem 0;
        display: flex;
        flex-direction: column;
    }
    
    /* User Bubble (Deep Teal Background, Pure White Text) */
    .chat-bubble-user {
        align-self: flex-end;
        background: linear-gradient(135deg, #09333F 0%, #175466 100%);
        color: #FFFFFF;
        padding: 1rem 1.4rem;
        border-radius: 18px 18px 2px 18px;
        max-width: 75%;
        box-shadow: 0 4px 15px rgba(9, 51, 63, 0.15);
        font-size: 0.95rem;
        line-height: 1.5;
        border: 1px solid rgba(255, 255, 255, 0.1);
        animation: slideInRight 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    }
    
    /* Assistant Bubble (Crisp White Background, Dark Navy Text) */
    .chat-bubble-assistant {
        align-self: flex-start;
        background: #FFFFFF;
        color: #0F172A;
        padding: 1.2rem 1.6rem;
        border-radius: 18px 18px 18px 2px;
        max-width: 80%;
        border-left: 5px solid #09333F;
        border-top: 1px solid #E2E8F0;
        border-right: 1px solid #E2E8F0;
        border-bottom: 1px solid #E2E8F0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        font-size: 1rem;
        line-height: 1.6;
        animation: slideInLeft 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    }
    
    .bubble-header {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.75rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    
    .header-user {
        color: #B2DFDB;
    }
    
    .header-assistant {
        color: #09333F;
        border-bottom: 1px solid #F1F5F9;
        padding-bottom: 0.3rem;
        margin-bottom: 0.6rem;
    }

    /* Collapsible Tool Details Container (Teal High-Contrast Card) */
    .tool-details {
        margin-top: 0.8rem;
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        overflow: hidden;
    }
    
    .tool-summary {
        background: #EBF5F7;
        padding: 0.6rem 1rem;
        cursor: pointer;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 0.85rem;
        font-weight: 600;
        color: #09333F;
        display: flex;
        align-items: center;
        justify-content: space-between;
        user-select: none;
    }
    
    .tool-summary:hover {
        background: #D4ECEF;
    }
    
    .tool-content {
        padding: 1rem;
        border-top: 1px solid #E2E8F0;
        background: #FFFFFF;
    }
    
    .tool-json-label {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 0.75rem;
        text-transform: uppercase;
        color: #64748B;
        margin-bottom: 0.3rem;
        font-weight: 700;
        letter-spacing: 0.05em;
    }
    
    /* Code Viewer for Tool Parameters */
    .tool-code {
        background: #0F172A !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 6px !important;
        padding: 0.6rem !important;
        color: #26C6DA !important;
        font-family: 'Fira Code', monospace !important;
        font-size: 0.8rem !important;
        overflow-x: auto;
        margin-bottom: 0.8rem;
    }
    
    /* Telegram Confirmation Card */
    .confirm-card {
        background: #FFFBEB;
        border: 1.5px solid #FCD34D;
        border-left: 5px solid #D97706;
        border-radius: 12px;
        padding: 1.2rem;
        margin: 1.2rem 0;
        box-shadow: 0 4px 15px rgba(217, 119, 6, 0.05);
        color: #92400E;
    }
    
    /* Animations */
    @keyframes slideInRight {
        from { opacity: 0; transform: translateX(20px); }
        to { opacity: 1; transform: translateX(0); }
    }
    
    @keyframes slideInLeft {
        from { opacity: 0; transform: translateX(-20px); }
        to { opacity: 1; transform: translateX(0); }
    }

    /* Chat Input Styling */
    div[data-testid="stChatInput"] {
        border-radius: 28px !important;
        background: #FFFFFF !important;
        border: 2px solid #09333F !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08) !important;
    }
    
    div[data-testid="stChatInput"] textarea {
        color: #0F172A !important;
    }

    /* Status logs (Light theme status box) */
    [data-testid="stStatusWidget"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-left: 5px solid #09333F !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05) !important;
    }
    
    [data-testid="stStatusWidget"] summary {
        font-family: 'Space Grotesk', sans-serif !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        color: #0F172A !important;
    }

    /* Buttons */
    .stButton>button {
        border-radius: 8px !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 600 !important;
    }

    /* Bulletproof style for the popover button as a perfect floating circle plus button in the bottom right corner */
    div.element-container:has(div[data-testid="stPopover"]),
    div.element-container:has(.stPopover),
    div.element-container:has(div[class*="stPopover"]),
    div[data-testid="stPopover"],
    .stPopover,
    div[class*="stPopover"] {
        position: fixed !important;
        bottom: 30px !important;
        right: 30px !important;
        left: auto !important; /* Forces right positioning to override any cached left rules */
        width: auto !important;
        z-index: 99999 !important;
    }
    
    div.element-container:has(div[data-testid="stPopover"]) button,
    div.element-container:has(.stPopover) button,
    div.element-container:has(div[class*="stPopover"]) button,
    div[data-testid="stPopover"] button,
    .stPopover button,
    div[class*="stPopover"] button {
        border-radius: 50% !important;
        width: 44px !important;
        height: 44px !important;
        min-width: 44px !important;
        max-width: 44px !important;
        padding: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-size: 1.3rem !important;
        background-color: #09333F !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: 0 4px 15px rgba(9, 51, 63, 0.4) !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    div.element-container:has(div[data-testid="stPopover"]) button:hover,
    div.element-container:has(.stPopover) button:hover,
    div.element-container:has(div[class*="stPopover"]) button:hover,
    div[data-testid="stPopover"] button:hover,
    .stPopover button:hover,
    div[class*="stPopover"] button:hover {
        background-color: #175466 !important;
        transform: scale(1.1) rotate(90deg) !important; /* Smooth rotate and expand animation! */
        box-shadow: 0 6px 20px rgba(23, 84, 102, 0.5) !important;
    }
    
    /* Hide the ugly default Streamlit down arrow SVG inside popover */
    div.element-container:has(div[data-testid="stPopover"]) button svg,
    div.element-container:has(.stPopover) button svg,
    div.element-container:has(div[class*="stPopover"]) button svg,
    div[data-testid="stPopover"] button svg,
    .stPopover button svg,
    div[class*="stPopover"] button svg,
    div[data-testid="stPopover"] svg,
    .stPopover svg {
        display: none !important;
    }

    /* Style the popover popup container to be very compact and small (width 250px) on the right side */
    div[data-testid="stPopover"] div[data-baseweb="popover"] {
        max-width: 250px !important;
        width: 250px !important;
    }
    
    div[data-testid="stPopoverBody"] {
        max-width: 250px !important;
        width: 250px !important;
        padding: 0.8rem !important;
        background-color: #FFFFFF !important; /* Premium light theme popup to match chat area */
        border: 1.5px solid #09333F !important;
        border-radius: 12px !important;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15) !important;
    }

    /* Override popover body typography to be clean and dark */
    div[data-testid="stPopoverBody"] h3 {
        color: #0F172A !important;
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.2rem !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }

    div[data-testid="stPopoverBody"] span {
        color: #64748B !important;
        font-size: 0.75rem !important;
    }
    
    /* Make the prompt buttons inside the popover very compact */
    div[data-testid="stPopoverBody"] button {
        font-size: 0.78rem !important;
        padding: 0.4rem 0.6rem !important;
        border-radius: 8px !important;
        margin-bottom: 0.4rem !important;
        background-color: #F1F5F9 !important;
        color: #0F172A !important;
        border: 1px solid #E2E8F0 !important;
        width: 100% !important;
    }
    
    div[data-testid="stPopoverBody"] button:hover {
        background-color: #09333F !important;
        color: #FFFFFF !important;
        border: 1px solid #09333F !important;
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
st.sidebar.markdown("""
<div class='sidebar-brand'>
    <div class='sidebar-brand-title'>VINUNI AI</div>
    <div class='sidebar-brand-subtitle'>Research Suite</div>
</div>
""", unsafe_allow_html=True)

# Sidebar Card 1: Connection & API Keys
st.sidebar.markdown("""
<div class='sidebar-card'>
    <div class='sidebar-card-title'>🔵 PREFLIGHT CHECKS</div>
""", unsafe_allow_html=True)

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
    st.sidebar.markdown(f"<div style='color: #10B981; font-size: 0.85rem; font-weight: 600; margin-top: 0.5rem;'>✔ {key_env_var} active</div>", unsafe_allow_html=True)
else:
    st.sidebar.markdown(f"<div style='color: #EF4444; font-size: 0.85rem; font-weight: 600; margin-top: 0.5rem;'>❌ {key_env_var} missing</div>", unsafe_allow_html=True)

# Telegram preflight check & UI configuration inputs
st.sidebar.markdown("<div style='border-top: 1px solid rgba(255,255,255,0.1); margin-top: 0.8rem; padding-top: 0.8rem;'></div>", unsafe_allow_html=True)
st.sidebar.markdown("<div style='font-size: 0.75rem; font-weight: 700; color: #38BDF8; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 0.5rem;'>📩 TELEGRAM DELIVERY</div>", unsafe_allow_html=True)

default_tele_token = os.getenv("TELEGRAM_BOT_TOKEN") or ""
default_tele_chat = os.getenv("TELEGRAM_CHAT_ID") or ""

ui_tele_token = st.sidebar.text_input(
    "Custom Bot Token",
    value=default_tele_token,
    type="password",
    placeholder="1234567890:ABC...",
    help="Default loaded from .env. Enter your own bot token to direct deliveries to your bot."
)

ui_tele_chat = st.sidebar.text_input(
    "Custom Chat ID",
    value=default_tele_chat,
    placeholder="987654321",
    help="Default loaded from .env. Enter your own Telegram chat ID to receive the summaries."
)

if ui_tele_token.strip() and ui_tele_chat.strip():
    st.sidebar.markdown("<div style='color: #10B981; font-size: 0.82rem; font-weight: 600; margin-top: 0.3rem;'>✔ Delivery Active</div>", unsafe_allow_html=True)
else:
    st.sidebar.markdown("<div style='color: #FBBF24; font-size: 0.82rem; font-weight: 600; margin-top: 0.3rem;'>⚠️ Delivery Inactive</div>", unsafe_allow_html=True)

st.sidebar.markdown("</div>", unsafe_allow_html=True)

# Sidebar Card 2: Model Tuning
st.sidebar.markdown("""
<div class='sidebar-card'>
    <div class='sidebar-card-title'>⚙️ MODEL TUNING</div>
""", unsafe_allow_html=True)

model_input = st.sidebar.text_input(
    "Custom Model (Optional)",
    placeholder="e.g. openai/gpt-4o-mini"
)

temp_input = st.sidebar.slider("Temperature", 0.0, 1.0, 0.0, 0.1)
max_rounds = st.sidebar.slider("Max Tool Rounds", 1, 6, 4, 1)
st.sidebar.markdown("</div>", unsafe_allow_html=True)

# Sidebar Card 3: Session Operations
st.sidebar.markdown("""
<div class='sidebar-card'>
    <div class='sidebar-card-title'>⚡ ACTIONS</div>
""", unsafe_allow_html=True)

if st.sidebar.button("Clear Chat History", type="secondary", use_container_width=True):
    st.session_state.history = []
    st.session_state.raw_messages = []
    st.session_state.awaiting_confirmation = False
    st.session_state.confirmation_payload = None
    st.rerun()
st.sidebar.markdown("</div>", unsafe_allow_html=True)

# ----------------- MAIN TITLE -----------------
st.markdown("""
<div class='header-container'>
    <div class='glow-title'>AI Research Assistant</div>
    <div class='glow-subtitle'>High-performance news & social media research platform utilizing v3 agent logic.</div>
</div>
""", unsafe_allow_html=True)

# ----------------- RENDERING BUBBLES -----------------
for turn in st.session_state.history:
    role = turn["role"]
    content = turn["content"]
    
    if role == "user":
        st.markdown(
            f"""
<div class='chat-container'>
<div class='chat-bubble-user'>
<div class='bubble-header header-user'>
<span style='margin-right:4px;'>🧑‍💻</span> YOU
</div>
<div>{content}</div>
</div>
</div>
""", 
            unsafe_allow_html=True
        )
    else:
        # Check if the content has tool call logs inside it
        if "TOOL_LOGS:" in content:
            parts = content.split("TOOL_LOGS:")
            text_part = parts[0]
            logs_part = parts[1]
            
            # Start assistant bubble
            bubble_html = f"""
<div class='chat-container'>
<div class='chat-bubble-assistant'>
<div class='bubble-header header-assistant'>
<span style='margin-right:4px;'>🤖</span> AGENT RESPONSE
</div>
<div style='color: #0F172A; font-weight: 500;'>{text_part}</div>
"""
            
            try:
                logs = json.loads(logs_part)
                for log in logs:
                    args_json = json.dumps(log['args'], ensure_ascii=False, indent=2)
                    res_val = log.get('result', {})
                    res_json = json.dumps(res_val, ensure_ascii=False, indent=2)
                    
                    bubble_html += f"""
<details class='tool-details'>
<summary class='tool-summary'>
<span>⚡ TOOL CALL: <b>{log['name']}</b></span>
<span style='color: #1E40AF;'>● COMPLETED</span>
</summary>
<div class='tool-content'>
<div class='tool-json-label'>Arguments</div>
<pre class='tool-code'>{args_json}</pre>
<div class='tool-json-label' style='margin-top: 0.8rem;'>Execution Result</div>
<pre class='tool-code'>{res_json}</pre>
</div>
</details>
"""
            except Exception:
                pass
            
            # Close bubble
            bubble_html += """
</div>
</div>
"""
            st.markdown(bubble_html, unsafe_allow_html=True)
        else:
            st.markdown(
                f"""
<div class='chat-container'>
<div class='chat-bubble-assistant'>
<div class='bubble-header header-assistant'>
<span style='margin-right:4px;'>🤖</span> AGENT RESPONSE
</div>
<div style='color: #0F172A; font-weight: 500;'>{content}</div>
</div>
</div>
""", 
                unsafe_allow_html=True
            )

# ----------------- BUTTON-CLICK TELEGRAM CONFIRMATION -----------------
if st.session_state.awaiting_confirmation:
    # Check if credentials are missing
    creds_missing = not ui_tele_token.strip() or not ui_tele_chat.strip()
    
    if creds_missing:
        st.markdown("""
<div class='confirm-card' style='background: #FFFBEB; border: 1.5px solid #FCD34D; border-left: 5px solid #D97706; color: #92400E; box-shadow: 0 4px 15px rgba(217, 119, 6, 0.05);'>
<div style='font-size: 1.1rem; font-weight: 700; margin-bottom: 0.5rem;'>⚠️ CHƯA CẤU HÌNH THÔNG TIN TELEGRAM</div>
<div style='font-size: 0.9rem; line-height: 1.5; margin-bottom: 0.8rem;'>
Bạn cần nhập thông tin gửi Telegram để hệ thống có thể chuyển giao kết quả:
</div>
<ol style='font-size: 0.85rem; padding-left: 1.2rem; margin-bottom: 0.8rem; line-height: 1.6;'>
  <li>Tìm và chat với <b>@BotFather</b> trên Telegram để tạo Bot mới và lấy <b>Bot Token</b>.</li>
  <li>Tìm và chat với <b>@userinfobot</b> trên Telegram để lấy <b>Chat ID</b> cá nhân của bạn.</li>
  <li><b>Nhập 2 thông tin này</b> vào bảng <b>📩 TELEGRAM DELIVERY</b> ở Sidebar (Menu) bên trái.</li>
</ol>
<div style='font-size: 0.85rem; font-weight: 600; color: #B45309;'>
👉 Điền thông tin ở Sidebar bên trái, sau đó bấm Xác nhận & Gửi đi bên dưới!
</div>
</div>
""", unsafe_allow_html=True)
    else:
        st.markdown("""
<div class='confirm-card' style='background: #EFF6FF; border: 1.5px solid #BFDBFE; border-left: 5px solid #3B82F6; color: #1E40AF; box-shadow: 0 4px 15px rgba(59, 130, 246, 0.05);'>
<div style='font-size: 1.05rem; font-weight: 700; margin-bottom: 0.3rem;'>🔔 XÁC NHẬN GỬI TIN NHẮN TELEGRAM</div>
<div style='font-size: 0.88rem; margin-bottom: 0.5rem;'>Hệ thống đã chuẩn bị sẵn nội dung tóm tắt để gửi đến Telegram của bạn. Hãy phê duyệt hành động này:</div>
</div>
""", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("👍 Xác nhận & Gửi đi", use_container_width=True, type="primary"):
            st.session_state.history.append({"role": "user", "content": "Có, đăng đi bạn"})
            st.session_state.awaiting_confirmation = False
            # Trigger process automatically
            st.session_state.trigger_query = "Có, đăng đi bạn"
            st.rerun()
    with col2:
        if st.button("👎 Hủy gửi tin nhắn", use_container_width=True):
            st.session_state.history.append({"role": "user", "content": "Không, đừng gửi nhé"})
            st.session_state.awaiting_confirmation = False
            # Trigger process automatically
            st.session_state.trigger_query = "Không, đừng gửi nhé"
            st.rerun()

# ----------------- QUICK GUIDE & POPUP TEMPLATES (➕ BUTTON AT BOTTOM RIGHT) -----------------
with st.popover("➕"):
    st.markdown("### 🧭 QUICK START TEMPLATES")
    st.caption("Click any button below to instantly trigger a research task:")
    
    if st.button("📰 Tin tức AI nổi bật hôm nay", use_container_width=True):
        st.session_state.history.append({"role": "user", "content": "Tin tức AI hôm nay có gì nổi bật?"})
        st.session_state.trigger_query = "Tin tức AI hôm nay có gì nổi bật?"
        st.rerun()
        
    if st.button("🐦 Tóm tắt tweet của Elon Musk", use_container_width=True):
        st.session_state.history.append({"role": "user", "content": "Tóm tắt 5 tweet mới nhất của Elon Musk"})
        st.session_state.trigger_query = "Tóm tắt 5 tweet mới nhất của Elon Musk"
        st.rerun()
        
    if st.button("🌐 Tóm tắt bài viết từ URL", use_container_width=True):
        st.session_state.history.append({"role": "user", "content": "Tóm tắt bài này giúp mình: https://openai.com/index/hello-gpt-4o/"})
        st.session_state.trigger_query = "Tóm tắt bài này giúp mình: https://openai.com/index/hello-gpt-4o/"
        st.rerun()
        
    if st.button("📩 Tóm tắt & gửi Telegram", use_container_width=True):
        st.session_state.history.append({"role": "user", "content": "Tìm tin tức AI hôm nay, tóm tắt và gửi vào tele của tôi"})
        st.session_state.trigger_query = "Tìm tin tức AI hôm nay, tóm tắt và gửi vào tele của tôi"
        st.rerun()
        
    if st.button("📅 Tính ngày thứ 2 tuần sau", use_container_width=True):
        st.session_state.history.append({"role": "user", "content": "chào bạn. thứ 2 tuần sau là ngày mấy"})
        st.session_state.trigger_query = "chào bạn. thứ 2 tuần sau là ngày mấy"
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
            f"""
<div class='chat-container'>
<div class='chat-bubble-user'>
<div class='bubble-header header-user'>
<span style='margin-right:4px;'>🧑‍💻</span> YOU
</div>
<div>{query_text}</div>
</div>
</div>
""", 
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
        
        with st.spinner("🤖 Thinking..."):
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
                        
                        # Temporarily override Telegram environment variables with custom UI values
                        old_env_token = os.environ.get("TELEGRAM_BOT_TOKEN")
                        old_env_chat = os.environ.get("TELEGRAM_CHAT_ID")
                        
                        if ui_tele_token.strip():
                            os.environ["TELEGRAM_BOT_TOKEN"] = ui_tele_token.strip()
                        if ui_tele_chat.strip():
                            os.environ["TELEGRAM_CHAT_ID"] = ui_tele_chat.strip()
                            
                        try:
                            # Executing the tool
                            event = execute_tool_call(call)
                            result = event.get("result", {})
                        finally:
                            # Restore original environment values
                            if old_env_token is not None:
                                os.environ["TELEGRAM_BOT_TOKEN"] = old_env_token
                            else:
                                os.environ.pop("TELEGRAM_BOT_TOKEN", None)
                                
                            if old_env_chat is not None:
                                os.environ["TELEGRAM_CHAT_ID"] = old_env_chat
                            else:
                                os.environ.pop("TELEGRAM_CHAT_ID", None)
                        
                        status.write("Output:")
                        status.code(json.dumps(result, ensure_ascii=False, indent=2), language="json")
                        status.update(label=f"✔ Completed: `{call.name}`", state="complete")
                    
                    rounds_tool_logs.append({
                        "name": call.name,
                        "args": call.args,
                        "result": result
                    })
                    non_clarification_events.append(event)
                    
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
        bubble_html = f"""
<div class='chat-container'>
<div class='chat-bubble-assistant'>
<div class='bubble-header header-assistant'>
<span style='margin-right:4px;'>🤖</span> AGENT RESPONSE
</div>
<div style='color: #0F172A; font-weight: 500;'>{assistant_final_response}</div>
"""
        
        # Package tool execution logs inside the assistant response if there are any
        if rounds_tool_logs:
            for log in rounds_tool_logs:
                args_json = json.dumps(log['args'], ensure_ascii=False, indent=2)
                res_val = log.get('result', {})
                res_json = json.dumps(res_val, ensure_ascii=False, indent=2)
                
                bubble_html += f"""
<details class='tool-details'>
<summary class='tool-summary'>
<span>⚡ TOOL CALL: <b>{log['name']}</b></span>
<span style='color: #1E40AF;'>● COMPLETED</span>
</summary>
<div class='tool-content'>
<div class='tool-json-label'>Arguments</div>
<pre class='tool-code'>{args_json}</pre>
<div class='tool-json-label' style='margin-top: 0.8rem;'>Execution Result</div>
<pre class='tool-code'>{res_json}</pre>
</div>
</details>
"""
        
        # Close bubble
        bubble_html += """
</div>
</div>
"""
        st.markdown(bubble_html, unsafe_allow_html=True)
        
        # Save to raw history including all intermediate tool calls and results
        working_messages.append({"role": "assistant", "content": assistant_final_response})
        new_raw_turns = working_messages[len(messages) - 1:]
        st.session_state.raw_messages.extend(new_raw_turns)
        
        # Package tool execution logs inside the visual history so it re-renders beautifully
        full_content = assistant_final_response
        if rounds_tool_logs:
            full_content += "TOOL_LOGS:" + json.dumps(rounds_tool_logs, ensure_ascii=False)
            
        st.session_state.history.append({"role": "assistant", "content": full_content})
        
        # Refresh page for clean bubble alignment
        st.rerun()
        
    except Exception as e:
        st.error(f"❌ Error during execution: {type(e).__name__}: {str(e)}")
        st.info("Ensure the selected model is configured with a valid API key in your `.env`.")
