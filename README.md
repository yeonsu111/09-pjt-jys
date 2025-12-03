# PJT09 📰SSAFY 뉴스 검색기 (Django REST Framework + Vue/axios)📰

네이버 뉴스 OpenAPI를 활용해 뉴스를 **검색/저장/조회**하고, 저장된 기사에 대해 **상세보기/북마크/모드 전환(전체/북마크)** 기능을 제공하는 API 연동형 웹 애플리케이션.  
백엔드는 **Django REST Framework**로 API를 제공하고, 프론트엔드는 **Vue(Vite) + axios**로 비동기 렌더링을 구현.

---

## 👍1. 구현 기능 설명👍

### F01. 네이버 뉴스 API 연동 및 DB 저장
- Naver Developers에서 발급받은 **Client ID / Secret**을 `.env`에 저장하여 관리
- Django에서 `requests`로 네이버 뉴스 API 호출 → 필요한 필드 가공 후 DB 저장
- **title(unique)** 기준으로 중복 저장 방지

### F02. 전체 뉴스 목록 출력
- 페이지 접속 시(초기 로드) **전체 뉴스 목록 API 자동 호출**
- 저장된 뉴스가 없으면 안내 문구 출력
- 전체 페이지 스크롤은 막고 **왼쪽 뉴스 리스트 영역만 스크롤** 가능하도록 UI 구성

### F03. 뉴스 상세보기
- 왼쪽 뉴스 제목 클릭 시 **상세 뉴스 API** 호출
- 오른쪽 상세 영역에 **제목 / 본문(description) / 발행일(pub_date) / 원문 링크** 표시
- 오른쪽 영역도 **독립 스크롤** 가능하도록 구현

### F04. 북마크 기능(토글)
- 뉴스 리스트에서 별(★) 클릭 시 **북마크 등록/해제(PATCH)** 요청
- DB에 `bookmarked(Boolean)` 상태 저장
- 화면에도 북마크 상태(별 활성/비활성) 즉시 반영

### F05. 전체보기 / 북마크보기 전환
- 상단 버튼 2개(전체 보기 / 북마크 보기)로 **표시 모드 전환**
- 북마크 보기 모드에서는 **bookmarked=true인 뉴스만 리스트 출력**
- 활성화된 버튼은 스타일로 구분
- 북마크 보기 모드에서 북마크 해제 시 리스트에서 즉시 제거


---

## ⌨️2. 구현 코드⌨️
---

![이미지](1.png)
---
![이미지](2.png)
---
![이미지](3.png)

---


## 🖥️3. 실행 방법🖥️

### 3-1) 백엔드(Django)
1. 가상환경 생성/활성화
   - Windows:
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
2. 패키지 설치
   ```bash
   pip install django djangorestframework requests python-dotenv django-cors-headers
   ```
3. `.env` 생성(※ 따옴표 없이 입력)
   ```env
   NAVER_CLIENT_ID=발급받은ID
   NAVER_CLIENT_SECRET=발급받은SECRET
   ```
4. 마이그레이션 & 서버 실행
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py runserver
   ```

### 3-2) 프론트엔드(Vue/Vite)
```bash
cd frontend
npm i
npm run dev
```

- 프론트: `http://localhost:5173`
- 백엔드: `http://127.0.0.1:8000`

---

## 🎉4. 실행화면🎉

![이미지](a.png)
---
![이미지](b.png)


---


## ❗5. 학습 내용 정리❗

- **DRF 기반 API 설계**
  - List/Retrieve/Custom(PATCH) 엔드포인트를 나눠 설계하며 “UI 요구사항을 만족시키는 API” 관점 학습
- **환경변수(.env) 관리**
  - `python-dotenv`로 키를 로드하고, `.gitignore`로 민감정보 커밋 방지의 중요성 체감
- **프론트 비동기 렌더링**
  - axios 요청 흐름(검색→저장→재조회), 상태 관리(mode/selected/loading) 방식 이해
- **CORS 이슈 대응**
  - 프론트(5173) / 백(8000) 분리 환경에서 CORS 설정 필요성 학습
- **UI 스크롤/레이아웃**
  - flex 레이아웃에서 `min-height:0`, 영역별 `overflow` 설정으로 “영역 독립 스크롤” 구현 경험

---

## 🤓6. 느낀 점🤓

- 단순히 API를 만들고 끝나는 게 아니라, **화면 요구사항(모드 전환, 북마크 토글, 상세보기)**을 만족하려면
  “어떤 데이터를 어떤 시점에 어떻게 호출할지”를 먼저 설계하는 게 중요하다는 걸 느꼈다.
- 특히 `.env` 로딩 문제나 CORS 같은 환경 이슈는 처음엔 막막했지만,
  원인을 한 단계씩 확인(요청 URL/응답/로그)하면서 디버깅해보는 습관이 많은 도움이 됐다.
- 앞으로는 기능 추가 전에 **API 명세와 화면 상태 흐름을 먼저 정리**하고 구현을 진행하는 방식으로 발전시키고 싶다.
