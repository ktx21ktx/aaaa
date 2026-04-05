# HANDOFF — 2026-04-05

다음 에이전트가 이 파일만 읽고 바로 이어갈 수 있도록 정리한 인수인계 문서입니다.

---

## 프로젝트 개요

**경로:** `C:\Antigravity\2026040501`  
**구성:** 빌드 도구 없음, 의존성 없음. 브라우저에서 직접 열면 동작.

| 파일 | 역할 |
|---|---|
| `calculator.html` | 3D 다크모드 계산기 (완성 상태) |
| `index.html` | 개인 포트폴리오 페이지 (플레이스홀더 포함, 수정 필요) |
| `CLAUDE.md` | Claude Code 작업 지침 |

---

## 현재 상태

### calculator.html — 완성
- 3D 뉴모피즘 디자인, CRT 스캔라인 + 인산 초록 글로우(`#00ff88`) 디스플레이
- 기능: 사칙연산, 연속 연산 체이닝, `+/-`, `%`, 소수점, Backspace
- 에러 처리: 0 나누기 → `"Error"` 표시, 에러 상태에서 입력 방어 완료
- 키보드 단축키 완전 지원 (0-9, `.`, `+`, `-`, `*`, `/`, `Enter`, `Escape`, `Backspace`)

### index.html — 플레이스홀더 상태 (수정 필요)
포트폴리오 페이지 전체 UI는 완성되어 있으나, 아래 내용들이 `<!-- 수정: ... -->` 주석으로 표시된 더미 데이터입니다:

| 항목 | 현재 값 | 수정 위치 |
|---|---|---|
| 이름 | `홍길동` | `<title>`, `<h1 class="hero-name">`, `<footer>` |
| 로고 | `HGD.DEV` | `<div class="nav-logo">` |
| 직함 | `풀스택 개발자` | `data-title` 속성 |
| 이메일 | `your@email.com` | `href="mailto:..."` |
| GitHub URL | `https://github.com/` | `href` (연락처 + 프로젝트 카드 3개) |
| LinkedIn URL | `https://linkedin.com/` | `href` |
| 프로젝트 3개 | `PROJECT ALPHA/BETA/GAMMA` | 프로젝트 카드 섹션 |
| 스킬 | Python 90%, TS 80% 등 | `data-w` 값 + `skill-name` 텍스트 |

---

## 시도한 것 / 성공한 것 / 실패한 것

이 세션에서는 코드 수정 작업 없이 HANDOFF.md 작성만 수행했습니다.

**이전 세션 기준 (git log 없음 → 히스토리 불명확):**
- `calculator.html`은 기능 완성 상태로 커밋 또는 저장된 것으로 보임
- `index.html`은 템플릿 형태로 생성된 상태 — 개인 정보 입력 단계가 남음

---

## 다음 단계

1. **index.html 개인화** — 위 표의 플레이스홀더를 실제 정보로 교체
2. **(선택) 프로젝트 카드 추가/삭제** — 현재 3개 고정, `projects-grid`에 `.project-card` 블록 추가 가능
3. **(선택) `// 01. ABOUT` 섹션 추가** — 현재 Hero 다음이 바로 Skills(`// 02`)로 번호가 건너뜀
4. **(선택) 계산기 ↔ 포트폴리오 연결** — `calculator.html`과 `index.html`은 현재 별개 파일로 연결 없음

---

## 실행 방법

```bash
# Windows
start calculator.html
start index.html
```

---

## 주의사항

- **응답은 반드시 한국어**로 작성 (CLAUDE.md 지침)
- 스타일 팔레트: 배경 `#0d0d1a`, 버튼 `#3a3a50`, 연산자 `#aa88ff`, 등호 `#00cc66`, 초기화 `#ff6b6b`
- git 초기화는 되어 있으나 커밋 없음 (`git log` 결과 없음)
