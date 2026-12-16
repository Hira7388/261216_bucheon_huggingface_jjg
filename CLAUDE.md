# 규칙 (반드시 준수)
- 레포/폴더명: `YYMMDD_bucheon_huggingface_이니셜` (현재 `261216_bucheon_huggingface_JJG`)
- 가상환경: conda `hugging`
- `.env`와 `hf_` 토큰은 절대 커밋·출력·문서에 쓰지 않는다. 예시는 `.env.example`만.
- 토큰 절약: 파일은 필요한 부분만 읽고, 응답은 짧게. 앱도 `max_tokens`/이미지 512px/캐시 유지.
- 결과물은 항상 가족 친화적. 폭력·혐오 묘사 금지, "재미로만" 문구 유지.
- 결정은 `docs/adr/`에 한 장씩 기록. 코드 구조/동작을 바꾸면 ADR 추가 + README 동기화.
- HF 호출은 `hf_utils.call_with_fallback`을 거친다(429/402 구분, 대체 모델).
- 이미지 프롬프트에는 LLM 자유 문장이나 한국어를 넣지 않는다(영문 era/job만).
- hook(`.claude/hooks/guard.py`)은 Write/Edit/Bash/PowerShell에서 토큰 문자열·`.env` 커밋을 막는다.
