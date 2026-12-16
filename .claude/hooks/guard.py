"""PreToolUse hook: HF 토큰 문자열 작성과 .env 커밋을 차단한다."""
import json
import re
import sys

data = json.load(sys.stdin)
ti = data.get("tool_input", {})
text = " ".join(str(ti.get(k, "")) for k in ("content", "new_string", "command"))

if re.search(r"hf_[A-Za-z0-9]{20,}", text):
    print("차단: HF 토큰으로 보이는 문자열이 포함되어 있습니다.", file=sys.stderr)
    sys.exit(2)

cmd = str(ti.get("command", ""))
if re.search(r"git\s+(add|commit)[^\n]*(\s|/)\.env(\s|$)", cmd) or re.search(r"git\s+add\s+(-f|--force)", cmd):
    print("차단: .env는 커밋할 수 없습니다.", file=sys.stderr)
    sys.exit(2)
