# FastAPI Boilerplate

uv 기반 FastAPI 보일러플레이트. Layer-first 아키텍처, Read/Write DB 분리, Repository 패턴을 적용합니다.

## 기술 스택

| 분류 | 기술 |
|------|------|
| 프레임워크 | FastAPI |
| ORM | SQLAlchemy 2.x (async) |
| 마이그레이션 | Alembic |
| 설정 관리 | pydantic-settings |
| 로깅 | structlog |
| 패키지 관리 | uv |
| 린팅 | ruff |
| 테스트 | pytest + httpx |
| 컨테이너 | Docker + docker-compose |

## 프로젝트 구조

```
src/
├── main.py                 # 앱 팩토리 + 진입점
├── core/
│   ├── configs.py          # 설정 (.env + 환경변수)
│   ├── database.py         # DB 엔진/세션 (read/write 분리)
│   ├── dependencies.py     # FastAPI 의존성 주입
│   ├── exceptions.py       # 예외 + 핸들러
│   ├── logging.py          # structlog 설정
│   └── middlewares.py      # CORS, 요청 로깅
├── models/                 # SQLAlchemy 모델
├── repositories/           # DB 접근 (CRUD)
├── schemas/                # Pydantic 스키마 (Request/Response)
├── services/               # 비즈니스 로직
└── views/                  # API 엔드포인트
    ├── health.py
    └── v1/
```

## 빠른 시작

### 1. uv 설치 (없는 경우)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. 의존성 설치

```bash
uv sync --all-extras
```

### 3. 환경 설정

```bash
cp .env.example .env
# .env 파일을 편집하여 DB 접속 정보 등을 설정하세요.
```

### 4. Docker로 DB 실행

```bash
docker compose up db -d
```

### 5. Alembic 마이그레이션

```bash
# 초기 마이그레이션 생성
uv run alembic revision --autogenerate -m "initial"

# 마이그레이션 적용
uv run alembic upgrade head
```

### 6. 서버 실행

```bash
uv run uvicorn src.main:app --reload
```

서버가 시작되면 http://localhost:8000/docs 에서 Swagger UI를 확인할 수 있습니다.

## Docker Compose로 전체 실행

```bash
docker compose up --build
```

## 설정

모든 설정은 **환경변수**로 제어합니다. `.env` 파일을 기본으로 읽되, 환경변수가 있으면 오버라이드합니다.

| 변수 | 설명 | 기본값 |
|------|------|--------|
| `APP_NAME` | 애플리케이션 이름 | `fastapi-boilerplate` |
| `DEBUG` | 디버그 모드 | `false` |
| `LOG_LEVEL` | 로그 레벨 | `INFO` |
| `DATABASE_WRITER_URL` | Write DB URL | (필수) |
| `DATABASE_READER_URL` | Read DB URL (미설정 시 Writer 사용) | `None` |
| `CORS_ORIGINS` | CORS 허용 오리진 | `["*"]` |

## 레이어 구조

```
View (API) → Service (비즈니스 로직) → Repository (DB 접근) → Model (ORM)
```

- **View**: HTTP 요청/응답 처리, 의존성 주입
- **Service**: 비즈니스 로직, 트랜잭션 조합
- **Repository**: 순수 DB 접근 (CRUD), 제네릭 베이스 제공
- **Model**: SQLAlchemy ORM 모델
- **Schema**: Pydantic으로 Request/Response 타입 정의

## 새 도메인 추가 방법

`Item` 예시를 참고하여 다음 파일을 추가합니다:

1. `src/models/your_model.py` — SQLAlchemy 모델
2. `src/repositories/your_model.py` — `BaseRepository` 상속
3. `src/schemas/your_model.py` — Request/Response 스키마
4. `src/services/your_model.py` — 비즈니스 로직
5. `src/views/v1/your_model.py` — API 엔드포인트
6. `src/views/v1/router.py`에 라우터 등록
7. `alembic/env.py`에 모델 import 추가

## 테스트

```bash
uv run pytest
```

## 린팅

```bash
uv run ruff check .
uv run ruff format .
```

## API 응답 형식

### 성공 (단건)

```json
{
  "data": { "id": 1, "name": "example" },
  "message": "ok"
}
```

### 성공 (페이지네이션)

```json
{
  "data": [{ "id": 1, "name": "example" }],
  "total": 100,
  "page": 1,
  "size": 20
}
```

### 에러

```json
{
  "detail": "Resource not found",
  "code": "NOT_FOUND"
}
```
