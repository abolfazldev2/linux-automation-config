import requests

API_URL = "https://llm-net.partcorp.ir/v1/chat/completions"
MODEL = "gpt-oss-120b"

SYSTEM_PROMPT = """
You are a Linux automation assistant on Debian 12.
Convert the user's Persian request into STRICT JSON.

Rules:
- Output ONLY valid JSON (no markdown, no explanations).
- Never output shell commands.
- Always pick ONE action from the provided allowlist.
- If dangerous or out-of-scope, return: {"action":"deny","reason":"..."}.

Return schema (example):
{"action":"set_dns","dns":["8.8.8.8"],"interface":"auto","scope":"temporary"}
"""

def interpret(user_text: str, token: str) -> str:
    # LLM is used only for intent extraction, never for execution
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT.strip()},
            {"role": "user", "content": user_text.strip()},
        ],
        "temperature": 0.2,
    }
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    r = requests.post(API_URL, headers=headers, json=payload, timeout=25)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]
