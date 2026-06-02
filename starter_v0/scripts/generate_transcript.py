from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime
import sys

# Reconfigure stdout/stderr for UTF-8 on Windows terminal
if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# Add starter_v0 to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))


from env_loader import load_lab_env
from providers import make_provider
from tools import TOOL_FUNCTIONS, load_tool_declarations, to_openai_tools
from versioning import build_artifact_version, artifact_version_dict
from chat import run_model_tool_loop, trim_history, now_iso, write_transcript, assistant_tool_message

def main():
    load_lab_env(ROOT)
    
    provider_name = "openrouter"
    version = "v3"
    system_prompt_path = ROOT / "artifacts" / "system_prompt.md"
    tools_path = ROOT / "artifacts" / "tools.yaml"
    transcripts_dir = ROOT / "transcripts"
    
    system_prompt = system_prompt_path.read_text(encoding="utf-8")
    tool_declarations = load_tool_declarations(tools_path)
    openai_tools = to_openai_tools(tool_declarations)
    provider = make_provider(provider_name)
    selected_model = getattr(provider, "default_model", None)
    artifact_version = build_artifact_version(version, system_prompt_path, tools_path)
    
    timestamp = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    transcript_id = f"v3_openrouter_simulated_{timestamp}"
    transcript_path = transcripts_dir / f"{transcript_id}.transcript.json"
    
    transcript = {
        "transcript_id": transcript_id,
        **artifact_version_dict(artifact_version),
        "provider": provider_name,
        "model": selected_model,
        "system_prompt": str(system_prompt_path),
        "tools": str(tools_path),
        "history_window": 5,
        "max_tool_rounds": 4,
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "turns": [],
    }
    
    # Pre-defined user turns to simulate the chat live requirements:
    # 1. A normal research request.
    # 2. A write action (Telegram send) which requires confirmation.
    # 3. Explicit yes confirmation to perform the write action.
    user_inputs = [
        "Tìm giúp mình các bài nghiên cứu về 'Self-Attention' trên arXiv nhé.",
        "Đăng nội dung 'Đã tìm thấy bài báo Self-Attention' lên Telegram giúp mình.",
        "Có, mình xác nhận đăng tin nhé."
    ]
    
    history = []
    print(f"Starting simulated chat session. Output will be saved to: {transcript_path}")
    
    for i, user_text in enumerate(user_inputs, 1):
        print(f"\nUser> {user_text}")
        
        messages = [
            {"role": "system", "content": system_prompt},
            *trim_history(history, 5),
            {"role": "user", "content": user_text},
        ]
        
        turn_record = {
            "turn_index": i,
            "started_at": now_iso(),
            "user": user_text,
            "status": "started",
            "assistant_text": None,
            "rounds": [],
            "tool_events": [],
        }
        
        try:
            result = run_model_tool_loop(
                provider=provider,
                messages=messages,
                tools=openai_tools,
                model=None,
                max_tool_rounds=4,
            )
            turn_record.update(result)
            assistant_text = result["assistant_text"]
            print(f"Agent> {assistant_text}")
            history.append({"role": "user", "content": user_text})
            history.append({"role": "assistant", "content": assistant_text})
        except Exception as exc:
            turn_record.update({
                "status": "provider_error",
                "error": f"{type(exc).__name__}: {str(exc)}",
            })
            print(f"ERROR> {turn_record['error']}")
            
        turn_record["ended_at"] = now_iso()
        transcript["turns"].append(turn_record)
        write_transcript(transcript_path, transcript)
        
    print(f"\nSimulated chat completed successfully!")
    print(f"Transcript saved to {transcript_path}")

if __name__ == "__main__":
    main()
