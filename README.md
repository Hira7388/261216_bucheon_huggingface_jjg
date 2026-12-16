# 🔮 오늘의 내 전생

이름과 생일을 넣으면 AI가 가상의 전생(시대·직업·이야기·황당한 사망 원인)과 귀여운 초상화를 만들어 줍니다.

> ⚠️ 재미로만 봐주세요. 모든 결과는 AI가 지어낸 허구입니다.

- 글: `deepseek-ai/DeepSeek-V3.2`
- 그림: `black-forest-labs/FLUX.1-dev` (초상화만 생성, 사망 장면은 그리지 않음)

## 설치

```bash
conda create -n hugging python=3.11 -y
conda activate hugging
pip install -r requirements.txt
```

## 토큰 설정

1. https://huggingface.co/settings/tokens 에서 **Read** 토큰을 발급합니다.
2. `.env.example`을 `.env`로 복사한 뒤 토큰을 입력합니다.

```
HF_TOKEN=hf_...
```

`.env`는 `.gitignore`에 등록되어 있어 깃에 올라가지 않습니다.

## 실행

```bash
streamlit run app.py
```
