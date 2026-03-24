# FastAPI Boilerplate Blueprint

## 기술 스택

- **패키지 관리**: uv
- **프레임워크**: FastAPI
- **ORM**: SQLAlchemy 2.x (async)
- **마이그레이션**: Alembic
- **설정**: pydantic-settings (.env + 환경변수 오버라이드)
- **로깅**: structlog (구조화된 로깅)
- **린팅/포매팅**: ruff
- **테스트**: pytest + pytest-asyncio + httpx
- **컨테이너**: Docker + docker-compose (PostgreSQL 포함)

## 아키텍처 원칙

- **Layer-first 패턴**: 도메인별이 아닌 레이어별 디렉토리 구성
- **Repository 패턴**: DB 접근은 반드시 repository를 통해
- **DB 싱글톤**: read/write 엔진 분리 가능
- **의존성 주입**: FastAPI Depends 활용
- **API 버저닝**: `/api/v1/` prefix

## 프로젝트 구조

```
boilerplate/
├── pyproject.toml
├── uv.lock
├── .env
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/
├── src/
│   ├── __init__.py
│   ├── main.py                      # FastAPI app 생성, 미들웨어/라우터 등록
│   ├── core/
│   │   ├── __init__.py
│   │   ├── configs.py               # pydantic-settings 기반 설정
│   │   ├── database.py              # DB 엔진/세션 싱글톤, read/write 분리
│   │   ├── dependencies.py          # 공통 의존성 (get_db 등)
│   │   ├── exceptions.py            # 커스텀 예외 + 핸들러
│   │   ├── logging.py               # structlog 설정
│   │   └── middlewares.py           # CORS, 요청 로깅 미들웨어
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py                  # DeclarativeBase, 공통 mixin (id, timestamps)
│   │   └── item.py                  # 예시 모델
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── base.py                  # BaseRepository (CRUD 제네릭)
│   │   └── item.py                  # 예시 리포지토리
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── base.py                  # 공통 응답 스키마, 페이지네이션
│   │   └── item.py                  # 예시 request/response 스키마
│   ├── services/
│   │   ├── __init__.py
│   │   └── item.py                  # 예시 서비스
│   └── views/
│       ├── __init__.py
│       ├── health.py                # 헬스체크 엔드포인트
│       └── v1/
│           ├── __init__.py
│           ├── router.py            # v1 라우터 집합
│           └── item.py              # 예시 Item 엔드포인트
└── tests/
    ├── __init__.py
    ├── conftest.py                  # 테스트 DB, 클라이언트 fixture
    └── views/
        ├── __init__.py
        └── test_health.py
```

## 상세 설계

### 1. 설정 관리 (`core/configs.py`)
- pydantic-settings의 `BaseSettings` 사용
- `.env` 파일을 기본으로 읽되, 환경변수가 있으면 오버라이드
- 단일 Settings 클래스 (dev/prod 구분 없이 환경변수로 제어)
- DB URL (writer/reader), 앱 포트, 로그 레벨, CORS origins 등

### 2. DB 설계 (`core/database.py`)
- AsyncEngine 싱글톤 (writer_engine, reader_engine)
- `DATABASE_WRITER_URL`, `DATABASE_READER_URL` 환경변수로 분리
- reader URL 미설정 시 writer URL로 폴백
- `async_sessionmaker`로 세션 팩토리 관리

### 3. Repository 레이어 (`repositories/base.py`)
- 제네릭 BaseRepository[ModelType]
- 기본 CRUD: get, get_multi, create, update, delete
- 페이지네이션 지원 (offset/limit)

### 4. 스키마 (`schemas/base.py`)
- `BaseResponse[T]`: 통일된 API 응답 형식 `{ data: T, message: str }`
- `PaginatedResponse[T]`: `{ data: list[T], total: int, page: int, size: int }`
- `ErrorResponse`: `{ detail: str, code: str }`

### 5. 예외 처리 (`core/exceptions.py`)
- `AppException(status_code, code, message)` 기본 예외
- `NotFoundException`, `BadRequestException` 등 파생
- FastAPI exception_handler로 통일된 에러 응답

### 6. 미들웨어 (`core/middlewares.py`)
- CORS: 설정 기반 origins
- 요청 로깅: structlog로 method, path, status_code, duration 기록

### 7. 로깅 (`core/logging.py`)
- structlog 설정
- JSON 포맷 출력 (prod 친화)
- request_id 바인딩 지원

### 8. 헬스체크 (`views/health.py`)
- `GET /health` → `{ "status": "ok" }`

### 9. 페이지네이션
- 쿼리 파라미터: `page` (default 1), `size` (default 20)
- `Depends`로 주입 가능한 페이지네이션 파라미터
