# 👗 OOTD Poster Studio

> 오늘 입은 옷을 적으면, 패브릭 스와치와 타이포그래피로 패션 매거진 같은 포스터를 만들어주는 웹앱

**Arts and Advanced Big Data · Generative Poster Web App**

---

## What is this?

지금까지 만든 *What Should I Wear Today?*(날씨 기반 옷차림 추천)와 *AI Stylist Studio*(AI 코디 상담)에 이어, 이번에는 **고른 옷을 하나의 그래픽 작품으로 남기는** 앱입니다.
오늘의 코디를 한 줄씩 적으면, 아이템마다 색을 입혀 천 조각(fabric swatch), 텍스타일 패턴, 굵은 제목 타이포그래피로 이루어진 900 × 1200 포스터를 만들어 줍니다.

## Features

| 기능 | 설명 |
|---|---|
| ✏️ Text | 포스터 제목, 이름(핸들), 오늘의 한 줄, 옷 아이템 목록(최대 6개) |
| 🎨 Palette | Latte, Pastel, Monochrome, Denim, Cherry |
| ⚡ Energy | Calm / Playful / Bold: 도형 수, 출렁임, 기울기가 달라짐 |
| 🧩 Layout | **Magazine cover**: 바느질선이 있는 천 조각들이 겹쳐진 표지 / **Swatch card**: 아이템별 원단 견본 카드 (가장자리 지그재그 컷) / **Textile pattern**: 스트라이프, 깅엄 체크, 도트 중 하나의 패턴 위에 라벨 |
| 🎲 Variation seed | 숫자를 바꾸면 도형이 새로 그려지고, 같은 숫자는 같은 포스터를 만듦 |
| ⬇️ Download | 900 × 1200 PNG 저장 |

## How it works

- 모든 그림은 **Pillow**로 그립니다. 2배 크기로 그린 뒤 줄여서 가장자리를 부드럽게 만듭니다.
- 천 조각은 모서리가 둥근 사각형(superellipse)에 사인파 출렁임을 더해 만들고, 그림자(blur)와 점선 바느질선을 넣었습니다.
- 종이 질감은 아주 옅은 점을 무작위로 흩뿌려 표현했습니다.
- 한글 입력도 보이도록 `packages.txt`로 나눔 폰트를 설치합니다. 폰트가 없으면 영문 기본 폰트(DejaVu)를 사용합니다.
- API 키나 외부 서비스 없이 Streamlit 세션 안에서만 작동하며, 입력한 글은 저장하지 않습니다.

## Files

```
app.py            Streamlit 앱 (포스터 생성 + 화면 구성)
requirements.txt  파이썬 라이브러리 (streamlit, pillow, matplotlib)
packages.txt      한글 폰트 설치 (fonts-nanum)
README.md         이 문서
```

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Credits

- 수업: Prof. Jahwan Koo, *Arts and Advanced Big Data*
- 이전 과제 *What Should I Wear Today?*, *AI Stylist Studio*와 같은 "옷차림" 주제로 이어서 만들었습니다.
- AI 활용: 프롬프트로 코드를 생성하고 수정하는 과정에서 Claude(Anthropic)를 사용했습니다.
