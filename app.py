import json
import os
import re
from datetime import date

import streamlit as st
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()

TEXT_MODEL = "deepseek-ai/DeepSeek-V3.2"
IMAGE_MODEL = "black-forest-labs/FLUX.1-dev"
DISCLAIMER = "⚠️ 이 서비스는 재미로만 봐주세요. 결과는 AI가 지어낸 허구입니다."

SYSTEM_PROMPT = """너는 유쾌한 '전생 리포터'다. 사용자의 이름과 생일을 보고 가상의 전생을 지어낸다.
반드시 아래 JSON만 출력한다(다른 말 금지).
{"era": "시대(예: 조선시대)", "job": "직업(10자 이내)", "story": "전생 이야기 3문장", "death": "사망 원인 1문장", "era_en": "era in English, 1-3 words", "job_en": "human job in English, 1-3 words"}
규칙:
- 전체 톤은 밝은 코미디. 한국어.
- death는 폭력, 피, 사고, 질병, 자살, 전쟁 없이 무해하고 황당한 개그로만 쓴다.
  (예: 너무 맛있는 국밥을 먹고 행복에 겨워 잠들었다)
- 실존 인물, 정치, 종교, 혐오 표현 금지."""

# 이미지 프롬프트는 LLM 글을 그대로 쓰지 않고 고정 템플릿에 era/job만 넣는다.
IMAGE_TEMPLATE = (
    "Cute storybook illustration, head-and-shoulders portrait of a single friendly "
    "human person (a real human face, not an animal, not a creature) working as a {job} "
    "in {era}, wearing period clothing, smiling, soft pastel colors, whimsical, "
    "family-friendly, no text"
)


def clean(text: str, limit: int = 30) -> str:
    """이미지 프롬프트에 넣을 짧은 문자열만 남긴다."""
    return re.sub(r"[^0-9A-Za-z ]", "", str(text))[:limit].strip()


@st.cache_resource
def get_client() -> InferenceClient:
    return InferenceClient(provider="auto", api_key=os.getenv("HF_TOKEN"))


@st.cache_data(show_spinner=False)
def past_life(name: str, birth: str) -> dict:
    res = get_client().chat.completions.create(
        model=TEXT_MODEL,
        max_tokens=400,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"이름: {name}\n생일: {birth}"},
        ],
    )
    raw = res.choices[0].message.content
    return json.loads(re.search(r"\{.*\}", raw, re.S).group())


@st.cache_data(show_spinner=False)
def portrait(era: str, job: str):
    prompt = IMAGE_TEMPLATE.format(era=clean(era) or "long ago", job=clean(job) or "traveler")
    return get_client().text_to_image(prompt, model=IMAGE_MODEL, width=512, height=512)


st.set_page_config(page_title="오늘의 내 전생", page_icon="🔮")
st.title("🔮 오늘의 내 전생")
st.warning(DISCLAIMER)

if not os.getenv("HF_TOKEN"):
    st.error(".env 파일에 HF_TOKEN을 설정해 주세요. (.env.example 참고)")
    st.stop()

name = st.text_input("이름", max_chars=20)
birth = st.date_input(
    "생일",
    value=None,
    min_value=date(1900, 1, 1),
    max_value=date.today(),
    format="YYYY-MM-DD",
)

if st.button("전생 보기 ✨", disabled=not (name.strip() and birth)):
    try:
        with st.spinner("전생을 불러오는 중..."):
            info = past_life(name.strip(), str(birth))
            img = portrait(info.get("era_en", ""), info.get("job_en", ""))
    except Exception as e:
        st.error(f"앗, 전생 연결이 불안정해요. 잠시 후 다시 시도해 주세요. ({type(e).__name__})")
        st.stop()

    st.subheader(f"{info['era']} · {info['job']}")
    st.image(img, caption="전생 초상화 (AI 생성)")
    st.write(info["story"])
    st.info(f"💀 사망 원인: {info['death']}")
    st.caption(DISCLAIMER)
