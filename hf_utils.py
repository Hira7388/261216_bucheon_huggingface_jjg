"""HF 호출의 한도(429)·크레딧(402) 오류 구분, 재시도, 대체 모델 전환."""
import re
import time

# 일본어 가나, 한자(CJK)가 섞이면 오타로 본다. (영어·숫자·기호는 허용)
_FOREIGN = re.compile(r"[぀-ヿ㐀-䶿一-鿿]")


def has_foreign_script(*texts) -> bool:
    """한국어 결과에 일본어/한자가 섞였는지 검사한다."""
    return any(_FOREIGN.search(str(t)) for t in texts)


class LimitError(Exception):
    """모든 모델이 한도/크레딧 문제로 실패했을 때."""

    def __init__(self, kind: str):
        super().__init__(kind)
        self.kind = kind  # "rate" | "credit"


def classify(e: Exception) -> str:
    """오류를 rate(429) / credit(402) / other 로 분류한다."""
    status = getattr(getattr(e, "response", None), "status_code", None)
    msg = str(e).lower()
    if status == 429 or "429" in msg or "rate limit" in msg or "too many requests" in msg:
        return "rate"
    if status == 402 or "402" in msg or "credit" in msg or "payment required" in msg:
        return "credit"
    return "other"


def call_with_fallback(fn, models, retry_wait: float = 2.0):
    """models 순서대로 fn(model)을 호출한다.

    - rate(429): 잠깐 쉬고 같은 모델을 1회 재시도, 그래도 안 되면 다음 모델
    - credit(402) / other: 바로 다음 모델
    모두 실패하면 한도 계열이면 LimitError, 아니면 마지막 오류를 던진다.
    """
    last, limit_kind = None, None
    for model in models:
        for attempt in range(2):
            try:
                return fn(model)
            except Exception as e:  # noqa: BLE001
                last = e
                kind = classify(e)
                if kind != "other":
                    limit_kind = kind
                if kind == "rate" and attempt == 0:
                    time.sleep(retry_wait)
                    continue
                break
    if limit_kind:
        raise LimitError(limit_kind) from last
    raise last
