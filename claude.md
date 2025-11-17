# Maria 프로젝트 - Claude AI 가이드

이 문서는 Claude AI가 Maria 프로젝트를 이해하고 효과적으로 작업할 수 있도록 작성되었습니다.

## 프로젝트 개요

Maria는 키움증권 OpenAPI를 사용하여 한국 주식 시장의 차트 데이터를 수집하고 MariaDB에 저장하는 자동화 시스템입니다.

### 핵심 기능
- 키움증권 API를 통한 실시간 주식 데이터 수집
- 1분봉, 일봉 차트 데이터 수집
- MariaDB(Synology NAS)에 데이터 저장
- 실시간 진행 상황 표시 및 로깅

## 프로젝트 구조

```
maria/
├── maria.py          # 메인 클래스 - 전체 시스템 조율
├── kiwoom_api.py     # 키움증권 OpenAPI 래퍼
├── maria_db.py       # MariaDB 연동 및 데이터 저장
├── config.py         # 환경 설정 관리
├── example.py        # 사용 예제
├── requirements.txt  # 패키지 의존성
├── .env.example      # 환경변수 템플릿
└── README.md         # 프로젝트 문서
```

## 주요 컴포넌트

### 1. maria.py
- **역할**: 메인 오케스트레이터
- **주요 메서드**:
  - `connect()`: 키움 API 및 MariaDB 연결
  - `get_chart_data()`: 차트 데이터 수집 로직
  - `print_progress()`: 진행 상황 출력
  - `run()`: 전체 프로세스 실행

### 2. kiwoom_api.py
- **역할**: 키움증권 OpenAPI 래퍼
- **주요 기능**:
  - API 로그인 및 연결
  - 종목 리스트 조회
  - 분봉/일봉 차트 데이터 조회
  - API 호출 제한 관리 (초당 5회, 시간당 1000회)

### 3. maria_db.py
- **역할**: MariaDB 데이터베이스 연동
- **주요 기능**:
  - 테이블 생성 및 관리
  - 차트 데이터 삽입 (중복 제거)
  - 트랜잭션 관리

### 4. config.py
- **역할**: 중앙 설정 관리
- **설정 항목**:
  - MariaDB 연결 정보
  - 키움 API 설정
  - API 요청 제한
  - 로깅 설정

## 기술 스택

- **언어**: Python 3.x
- **플랫폼**: Windows (키움 OpenAPI는 Windows 전용)
- **GUI**: PyQt5 (키움 API 요구사항)
- **데이터베이스**: MariaDB
- **주요 라이브러리**:
  - pywin32: Windows COM 객체 접근
  - PyQt5: GUI 이벤트 루프
  - pymysql/sqlalchemy: 데이터베이스 연동
  - pandas: 데이터 처리
  - python-dotenv: 환경변수 관리

## 개발 시 주의사항

### 1. Windows 전용 환경
- 키움 OpenAPI는 Windows에서만 작동합니다
- pywin32 라이브러리 사용 코드는 다른 OS에서 실행 불가

### 2. API 호출 제한
- **초당 제한**: 5회
- **시간당 제한**: 1000회
- `REQUEST_DELAY = 0.2` 초를 준수해야 합니다
- 제한 초과 시 API 접근이 차단될 수 있습니다

### 3. PyQt5 이벤트 루프
- 키움 API는 PyQt5의 이벤트 루프가 필요합니다
- QApplication 인스턴스가 반드시 존재해야 합니다

### 4. 인코딩
- 한글 처리를 위해 UTF-8 인코딩 사용
- 로그 파일도 UTF-8로 저장됩니다

### 5. 보안
- `.env` 파일에 민감한 정보 저장
- `.env` 파일은 `.gitignore`에 포함되어 있음
- 절대 하드코딩하지 말 것

## 코딩 스타일

### 문서화
- 모든 클래스와 메서드에 docstring 작성
- Google 스타일 docstring 사용
- 한글로 작성

### 네이밍
- 클래스: PascalCase (예: `Maria`, `KiwoomAPI`)
- 함수/변수: snake_case (예: `get_chart_data`, `code_list`)
- 상수: UPPER_SNAKE_CASE (예: `REQUEST_DELAY`)

### 로깅
- `logging` 모듈 사용
- 레벨: INFO (일반 정보), ERROR (오류)
- 파일과 콘솔에 동시 출력

## 일반적인 작업 가이드

### 새로운 차트 타입 추가
1. `config.py`의 `CHART_TYPES`에 정의 추가
2. `kiwoom_api.py`에 조회 메서드 추가
3. `maria_db.py`에 테이블 및 삽입 메서드 추가
4. `maria.py`의 `get_chart_data()`에 호출 로직 추가

### 데이터베이스 스키마 수정
1. `maria_db.py`의 해당 테이블 생성 SQL 수정
2. 기존 테이블은 수동으로 마이그레이션 필요
3. 테스트 후 배포

### API 제한 조정
1. `config.py`의 `REQUEST_DELAY` 또는 `REQUEST_PER_HOUR` 수정
2. 키움증권의 공식 제한을 초과하지 않도록 주의

## 디버깅 팁

### 로그 확인
- `maria.log` 파일에 모든 실행 로그 기록
- 오류 발생 시 스택 트레이스 확인

### 일반적인 문제

1. **키움 로그인 실패**
   - 키움 OpenAPI Plus가 설치되어 있는지 확인
   - 계좌 정보가 정확한지 확인

2. **데이터베이스 연결 실패**
   - `.env` 파일의 DB 설정 확인
   - MariaDB 서버가 실행 중인지 확인
   - 방화벽/포트 설정 확인

3. **데이터 수집 중단**
   - API 호출 제한 초과 여부 확인
   - 네트워크 연결 상태 확인

## 환경 설정

### 필수 환경변수 (.env)
```
MARIA_HOST=your_nas_ip
MARIA_PORT=3306
MARIA_USER=your_username
MARIA_PASSWORD=your_password
MARIA_DATABASE=stock_data
KIWOOM_ACCOUNT=your_account_number
```

## 테스트

현재 프로젝트에는 자동화된 테스트가 없습니다. 테스트 추가 시:
- `pytest` 사용 권장
- Windows 전용이므로 CI/CD 구성 시 주의
- 키움 API는 실제 계정이 필요하므로 Mock 객체 사용 권장

## 배포

1. Windows 서버 또는 PC에 Python 설치
2. 키움 OpenAPI Plus 설치
3. 의존성 설치: `pip install -r requirements.txt`
4. `.env` 파일 설정
5. 스케줄러(Windows Task Scheduler) 등록

## 참고 자료

- [키움증권 OpenAPI 가이드](https://www.kiwoom.com/h/customer/download/VOpenApiInfoView)
- [PyQt5 문서](https://www.riverbankcomputing.com/static/Docs/PyQt5/)
- [MariaDB 문서](https://mariadb.org/documentation/)

---

이 문서는 프로젝트 변경 사항에 따라 업데이트되어야 합니다.
