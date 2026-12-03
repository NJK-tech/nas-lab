# Nano-AI Semiconductor Laboratory (NAS Lab) homepage

나노인공지능반도체연구실 홈페이지. `main` 브랜치에 올리면 GitHub Actions가 자동으로 빌드해 GitHub Pages에 게시합니다.

## 내용 수정 방법 — `data/` 폴더의 파일만 고치면 됩니다

| 바꿀 내용 | 파일 |
|---|---|
| 연구실 소개, 교수 이력, 연구 분야, 연락처 | `data/lab.yml` |
| 구성원, 졸업생 | `data/people.yml` |
| 소식 | `data/news.yml` |
| 논문 | `data/papers.yml` |
| 학회 발표 | `data/presentations.yml` |
| 특허 | `data/patents.yml` |
| 저서 | `data/books.yml` |

- 목록은 최신 항목이 위에 오도록 추가합니다. 논문·발표는 연도별로 자동 정렬됩니다.
- 논문 상태: `status: submitted`(투고) / `status: accepted`(게재 승인) / 생략(게재 완료).
- 학생이 졸업하면 `members`에서 지우고 `alumni`에 진로(`now`)와 함께 추가합니다.
- 사진은 `assets/img/`에 넣고 경로를 적습니다.

## 화면 구성 수정
`templates/`(페이지 틀), `assets/css/style.css`(디자인).

## 로컬 미리보기
```
pip install pyyaml jinja2
python build.py    # _site/ 에 생성
```

## 업데이트 원칙 (Claude가 작업할 때)
- 공개 사이트이므로 교수님 승인 없이 `main`에 반영하지 않습니다.
- 학생 개인 연락처(개인 이메일 등)는 본인 동의 없이 싣지 않습니다.
- 투고 중(submitted) 논문은 제목만 싣고 저자·학술지는 적지 않습니다.
