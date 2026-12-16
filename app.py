import html
import json
import os
import random
import re
from calendar import monthrange
from datetime import date
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

from hf_utils import LimitError, call_with_fallback, has_foreign_script

load_dotenv()

# 앞 모델이 한도/오류로 실패하면 뒤 모델로 자동 전환한다.
TEXT_MODELS = ["deepseek-ai/DeepSeek-V3.2", "meta-llama/Llama-3.3-70B-Instruct"]
IMAGE_MODELS = ["black-forest-labs/FLUX.1-dev", "black-forest-labs/FLUX.1-schnell"]
DISCLAIMER = "⚠️ 이 서비스는 재미로만 봐주세요. 결과는 AI가 지어낸 허구입니다."

# 시대는 AI에게 맡기면 예시(조선시대)에 쏠리므로 코드에서 고른다. (이름+생일 시드 → 같은 사람은 같은 결과)
ERAS = [
    "선사시대", "고조선", "삼국시대", "고려시대", "조선시대", "대한제국",
    "고대 이집트", "고대 그리스", "로마 제국", "중세 유럽", "바이킹 시대",
    "몽골 제국", "르네상스 이탈리아", "에도 시대 일본", "대항해시대",
    "당나라", "마야 문명", "1920년대 파리", "서부 개척 시대", "빅토리아 시대 영국",
]

LIMIT_MSG = {
    "rate": "요청이 몰려 한도(429)에 걸렸어요. 1분쯤 뒤에 다시 눌러 주세요.",
    "credit": "이번 달 무료 크레딧을 모두 썼어요(402). 내일 또는 다음 달에 다시 만나요.",
}

SYSTEM_PROMPT = """너는 유쾌한 '전생 리포터'다. 사용자의 이름과 생일을 보고 가상의 전생을 지어낸다.
반드시 아래 JSON만 출력한다(다른 말 금지).
{"era": "사용자 메시지에 주어진 시대 그대로", "job": "직업(10자 이내)", "story": "전생 이야기 3문장", "death": "사망 원인 1문장", "era_en": "era in English, 1-3 words", "job_en": "human job in English, 1-3 words"}
말투: 친근하고 장난스러운 해요체로 짧게 말한다(예: "~했답니다", "~였어요").
규칙:
- 전체 톤은 밝은 코미디. 한국어. 답변은 짧게.
- 한글만 사용한다(일본어·한자·영어 단어를 섞지 않는다). 단, era_en/job_en은 영어.
- 쉬운 단어와 짧은 문장만 쓴다. 맞춤법을 지킨다(받침과 ㄹ 받침 활용에 주의: 골다가, 놀다가).
- death는 폭력, 피, 사고, 질병, 자살, 전쟁 없이 무해하고 황당한 개그로만 쓴다.
  (예: 너무 맛있는 국밥을 먹고 행복에 겨워 잠들었다)
- 실존 인물, 정치, 종교, 혐오 표현 금지."""

# 이미지 프롬프트는 LLM 글을 그대로 쓰지 않고 고정 템플릿에 era/job(영어)만 넣는다.
IMAGE_TEMPLATE = (
    "Storybook illustration, head-and-shoulders portrait of an ordinary friendly person, "
    "realistic human face and human proportions, working as a {job} in {era}, "
    "wearing period clothing, smiling, soft pastel colors, family-friendly"
)


def clean(text: str, limit: int = 30) -> str:
    """이미지 프롬프트에 넣을 짧은 영문/숫자 문자열만 남긴다."""
    return re.sub(r"[^0-9A-Za-z ]", "", str(text))[:limit].strip()


@st.cache_resource
def get_client() -> InferenceClient:
    return InferenceClient(provider="auto", api_key=os.getenv("HF_TOKEN"))


@st.cache_data(show_spinner=False)
def past_life(name: str, birth: str) -> dict:
    era = random.Random(f"{name}|{birth}").choice(ERAS)

    def call(model):
        data = None
        for _ in range(2):  # 일본어/한자가 섞이면 같은 모델로 1회만 다시 요청
            res = get_client().chat.completions.create(
                model=model,
                max_tokens=400,
                temperature=0.6,  # 낮춰서 엉뚱한 글자(오타)가 나올 확률을 줄인다
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"이름: {name}\n생일: {birth}\n시대: {era}"},
                ],
            )
            raw = res.choices[0].message.content
            data = json.loads(re.search(r"\{.*\}", raw, re.S).group())
            if not has_foreign_script(data.get("era"), data.get("job"), data.get("story"), data.get("death")):
                break
        return data

    return call_with_fallback(call, TEXT_MODELS)


@st.cache_data(show_spinner=False)
def portrait(era: str, job: str):
    prompt = IMAGE_TEMPLATE.format(era=clean(era) or "long ago", job=clean(job) or "traveler")
    return call_with_fallback(
        lambda m: get_client().text_to_image(prompt, model=m, width=512, height=512),
        IMAGE_MODELS,
    )


APP_TITLE = "나 전생에 뭐였게?"

st.set_page_config(page_title=f"{APP_TITLE} 🔮", page_icon="🔮")
st.markdown(f"<style>{(Path(__file__).parent / 'style.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
# 아래 HTML은 고정 문자열만 사용한다(사용자 입력 없음).
st.markdown(
    f"""
<div class="hero">
  <div class="orb">🔮</div>
  <h1 class="hero-title">{APP_TITLE}</h1>
  <p class="hero-sub">이름이랑 생일만 넣으면 <b>3초 컷</b></p>
  <div class="chips">
    <span class="chip">⏱ 3초 컷</span>
    <span class="chip">🎨 AI 초상화</span>
    <span class="chip">😂 재미로만 보세요</span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

if not os.getenv("HF_TOKEN"):
    st.error(".env 파일에 HF_TOKEN을 설정해 주세요. (.env.example 참고)")
    st.stop()

today = date.today()
with st.container(border=True):
    name = st.text_input("이름", max_chars=20, placeholder="예: 홍길동")
    # st.date_input의 연도 목록은 약 20년치에서 끊기므로(2007년 이전 선택 불가) 선택 상자로 대체한다.
    c_year, c_month, c_day = st.columns([2, 1, 1])
    year = c_year.selectbox("태어난 날", range(today.year, 1899, -1), index=None, placeholder="년")
    month = c_month.selectbox("월", range(1, 13), index=None, placeholder="월", label_visibility="hidden")
    last_day = monthrange(year or 2000, month or 1)[1]
    day = c_day.selectbox("일", range(1, last_day + 1), index=None, placeholder="일", label_visibility="hidden")

    birth = None
    if year and month and day:
        picked = date(year, month, day)
        if picked > today:
            st.warning("미래의 날짜는 선택할 수 없어요.")
        else:
            birth = picked

    go = st.button("내 전생 확인하기 ✨", type="primary", width="stretch", disabled=not (name.strip() and birth))
    st.caption(DISCLAIMER)

@st.dialog("🔮 당신의 전생", width="large")
def show_result(res: dict):
    info, img = res["info"], res["img"]
    title = html.escape(f"{info.get('era', '')} · {info.get('job', '')}")
    st.markdown(f"<h3 style='text-align:center'>{title}</h3>", unsafe_allow_html=True)
    if img is not None:
        _, mid, _ = st.columns([5, 4, 5])
        mid.image(img, caption="전생 초상화 (AI 생성)", width="stretch")
    st.write(info.get("story", ""))
    st.info(f"💀 사망 원인: {info.get('death', '')}")
    st.caption(DISCLAIMER)


if go:
    try:
        with st.spinner("🔮 전생 서버에 접속 중..."):
            info = past_life(name.strip(), str(birth))
    except LimitError as e:
        st.error(LIMIT_MSG[e.kind])
        st.stop()
    except Exception as e:
        st.error(f"앗, 전생 연결이 불안정해요. 잠시 후 다시 시도해 주세요. ({type(e).__name__})")
        st.stop()

    img = None
    try:
        with st.spinner("🎨 전생 초상화 그리는 중..."):
            img = portrait(info.get("era_en", ""), info.get("job_en", ""))
    except LimitError as e:
        st.info(f"초상화는 건너뛰었어요. {LIMIT_MSG[e.kind]}")
    except Exception as e:
        st.info(f"초상화는 건너뛰었어요. ({type(e).__name__})")

    # 로딩이 모두 끝난 뒤에 팝업을 연다. 닫아도 다시 볼 수 있게 저장해 둔다.
    st.session_state.result = {"info": info, "img": img}
    show_result(st.session_state.result)

# 팝업을 닫아도 화면이 다시 그려지지 않으므로, 결과가 있으면 항상 버튼을 그린다.
if "result" in st.session_state:
    if st.button("결과 다시 보기 🔁"):
        show_result(st.session_state.result)
