# 261216_bucheon_huggingface_jjg

### 🔮 나 전생에 뭐였게?

**이름이랑 생일만 넣으면, 딱 3초!** ⏱
내 전생의 **시대 · 직업 · 인생 스토리**가 한 번에 공개돼요.
거기에 **AI가 그려준 내 전생 초상화**까지 🎨

그리고 마지막엔... **사망 원인**이 너무 황당해서 웃음이 터집니다 😂
친구 이름도 넣어보세요. 서로 전생 비교하면 더 재밌어요 👀

👇 **지금 바로 내 전생 확인하러 가기!**

> ⚠️ 재미로만 봐주세요. 모든 결과는 AI가 지어낸 이야기예요.

## 기능
- 앱 이름은 **"나 전생에 뭐였게?"** 입니다. (파스텔 그라데이션 화면, 떠다니는 수정구슬, 맥박 치는 버튼으로 첫 3초에 눈길을 끄는 메인 화면)
- 이름과 생일을 입력하면 AI가 가상의 **전생**(시대·직업·이야기·황당한 사망 원인)을 만들어 줍니다.
- 시대는 20개(선사시대·고대 이집트·바이킹·마야 문명 등) 중 이름+생일로 정해져, 같은 사람은 항상 같은 전생이 나옵니다.
- 전생 직업에 맞는 귀여운 **초상화**를 함께 생성합니다. (초상화만 생성하며, 사망 장면은 그리지 않습니다.)
- 결과는 **팝업**으로 한 번에 공개되며, 닫아도 "결과 다시 보기" 버튼으로 다시 볼 수 있습니다. (추가 호출 없음)
- 모든 결과는 가족 친화적인 코미디 톤이며, 화면에 "재미로만 봐주세요" 문구가 표시됩니다.
- 생일은 년·월·일 선택 상자로 1900년 ~ 오늘까지 고를 수 있습니다. (연도는 타이핑 검색 가능, 없는 날짜·미래 날짜는 선택 불가)

### 토큰 한도 대응
- 오류를 **한도(429)**, **크레딧 소진(402)**, **기타**로 구분해 각각 다른 안내 문구를 보여 줍니다.
- 429는 2초 쉬고 같은 모델을 **1회 재시도**하고, 그래도 안 되면 **대체 모델**로 자동 전환합니다.
  - 글: `DeepSeek-V3.2` → `Llama-3.3-70B-Instruct`
  - 그림: `FLUX.1-dev` → `FLUX.1-schnell`
- 그림만 실패하면 초상화를 건너뛰고 글 결과는 그대로 보여 줍니다.
- 구현: `hf_utils.py`의 `call_with_fallback`, `classify`

### 오타 완화
- `temperature=0.6`으로 낮추고, 결과에 일본어·한자가 섞이면 같은 모델로 1회 다시 요청합니다.
- 프롬프트에서 쉬운 단어·짧은 문장·맞춤법을 지시합니다. (한글끼리의 맞춤법 오타는 완전히 막을 수 없습니다.)

### 토큰 절약
- 글 생성 `max_tokens=400`, 이미지는 512×512로 제한합니다.
- 시스템 프롬프트에서 "3문장/1문장, 답변은 짧게"를 지시합니다.
- 같은 이름+생일은 `st.cache_data`로 **캐시**해 다시 호출하지 않습니다.
- 대화 기록을 쌓지 않고 매번 **단발 호출**하므로 요청이 길어지지 않습니다.
- 이미지 프롬프트는 짧은 고정 템플릿에 영어 단어 2개만 넣습니다.

## 파일 구성
- `app.py` : Streamlit 앱 본체 (입력 → 전생 글 생성 → 초상화 생성 → 출력)
- `style.css` : 메인 화면 스타일(파스텔 배경, 애니메이션, CTA 버튼)
- `hf_utils.py` : 한도(429/402) 구분, 재시도, 대체 모델 전환
- `requirements.txt` : 필요한 라이브러리 목록
- `.env.example` : 환경변수 예시 (실제 `.env`는 깃에 올리지 않음)
- `.gitignore` : `.env` 등 제외 목록
- `CLAUDE.md` : 개발 규칙 (파일명·보안·톤)
- `docs/adr/` : 의사결정 기록(ADR) — 0001 주제 선정, 0002 실행 테스트 후 보완, 0003 결과 팝업, 0004 메인 UI·제목
- `docs/screenshot-main.jpg`, `docs/screenshot.jpg` : 실행 화면(입력 화면, 결과 팝업)
- `.claude/` : 토큰/`.env` 커밋 방지 hook

## 설치
```bash
conda create -n hugging python=3.11 -y
conda activate hugging
pip install -r requirements.txt
```

## HF 토큰 설정 (HF_TOKEN)
1. https://huggingface.co/settings/tokens 에서 **Read** 토큰을 발급합니다.
2. `.env.example`을 `.env`로 복사하고 토큰을 입력합니다.
   ```
   HF_TOKEN=hf_...
   ```
3. `.env`는 `.gitignore`에 등록되어 있어 깃에 올라가지 않습니다.

## 실행
```bash
streamlit run app.py
```
브라우저에서 http://localhost:8501 이 열립니다.

## 동작 흐름도 (Flowchart)
```mermaid
flowchart TD
    A[이름·생일 입력] --> B{HF_TOKEN 있음?}
    B -- 아니오 --> C[.env 안내 후 중지]
    B -- 예 --> D[DeepSeek-V3.2: 전생 JSON 생성]
    D -- 429/오류 --> D2[재시도 후 Llama-3.3 로 전환]
    D2 --> E
    D --> E[영어 시대·직업만 고정 템플릿에 삽입]
    E --> F[FLUX.1-dev: 초상화 생성]
    F -- 429/오류 --> F2[재시도 후 FLUX.1-schnell 로 전환]
    F2 --> G
    F --> G[초상화 + 이야기 + 사망 원인을 팝업으로 출력]
    G --> H[재미로만 보라는 문구 표시]
```

## 실행 화면
입력 화면

![입력 화면](docs/screenshot-main.jpg)

결과 팝업

![결과 팝업](docs/screenshot.jpg)

## 사용 모델
- 텍스트: [`deepseek-ai/DeepSeek-V3.2`](https://huggingface.co/deepseek-ai/DeepSeek-V3.2) (대체: `meta-llama/Llama-3.3-70B-Instruct`)
- 이미지: [`black-forest-labs/FLUX.1-dev`](https://huggingface.co/black-forest-labs/FLUX.1-dev) (대체: `black-forest-labs/FLUX.1-schnell`)
