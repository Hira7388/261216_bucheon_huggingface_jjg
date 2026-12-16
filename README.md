# 261216_bucheon_huggingface_JJG

## 기능
- 이름과 생일을 입력하면 AI가 가상의 **전생**(시대·직업·이야기·황당한 사망 원인)을 만들어 줍니다.
- 전생 직업에 맞는 귀여운 **초상화**를 함께 생성합니다. (초상화만 생성하며, 사망 장면은 그리지 않습니다.)
- 모든 결과는 가족 친화적인 코미디 톤이며, 화면에 "재미로만 봐주세요" 문구가 표시됩니다.
- 같은 입력은 캐시되어 토큰을 아낍니다.

## 파일 구성
- `app.py` : Streamlit 앱 본체 (입력 → 전생 글 생성 → 초상화 생성 → 출력)
- `requirements.txt` : 필요한 라이브러리 목록
- `.env.example` : 환경변수 예시 (실제 `.env`는 깃에 올리지 않음)
- `.gitignore` : `.env` 등 제외 목록
- `CLAUDE.md` : 개발 규칙 (파일명·보안·톤)
- `docs/adr/0001-topic-past-life.md` : 주제 선정 기록(ADR)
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
    D --> E[시대·직업만 추출해 고정 템플릿에 삽입]
    E --> F[FLUX.1-dev: 초상화 생성]
    F --> G[초상화 + 이야기 + 사망 원인 출력]
    G --> H[재미로만 보라는 문구 표시]
```

## 실행 화면
- (스크린샷 추가 예정)

## 사용 모델
- 텍스트: [`deepseek-ai/DeepSeek-V3.2`](https://huggingface.co/deepseek-ai/DeepSeek-V3.2)
- 이미지: [`black-forest-labs/FLUX.1-dev`](https://huggingface.co/black-forest-labs/FLUX.1-dev)
