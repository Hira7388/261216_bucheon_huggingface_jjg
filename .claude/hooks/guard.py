"""PreToolUse hook: HF 토큰 문자열 작성과 .env 커밋을 차단한다.

Windows 파이썬은 stdin/stderr 기본 인코딩이 cp949라서, 한글이 섞인 입력을 읽다
오류가 나거나(=차단 못 하고 통과) 메시지가 깨진다. 입출력을 UTF-8로 고정한다.
"""
import json
import re
import sys

try:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
except Exception:  # 입력을 해석하지 못하면 막지 않고 통과(훅 오류로 작업이 멈추지 않게)
    sys.exit(0)

ti = data.get("tool_input", {}) or {}
text = " ".join(str(ti.get(k, "")) for k in ("content", "new_string", "command"))


def block(msg: str) -> None:
    sys.stderr.buffer.write((msg + "\n").encode("utf-8"))
    sys.exit(2)


if re.search(r"hf_[A-Za-z0-9]{20,}", text):
    block("차단: HF 토큰으로 보이는 문자열이 포함되어 있습니다. (Blocked: HF token-like string)")

cmd = str(ti.get("command", ""))
if re.search(r"git\s+(add|commit)[^\n]*(\s|/)\.env(\s|$)", cmd) or re.search(r"git\s+add\s+(-f|--force)", cmd):
    block("차단: .env는 커밋할 수 없습니다. (Blocked: do not commit .env)")
