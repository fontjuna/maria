# Maria - 키움 차트 데이터 수집기

키움증권 OpenAPI를 사용하여 차트 데이터를 가져오고 MariaDB(Synology NAS)에 저장하는 시스템

## 주요 기능

- 키움증권 API 연동
- 1분봉 및 일봉 차트 데이터 수집
- 실시간 진행 상황 표시
- MariaDB 저장

## 설치

```bash
pip install -r requirements.txt
```

## 설정

`.env` 파일 생성:

```
# MariaDB 설정
MARIA_HOST=your_nas_ip
MARIA_PORT=3306
MARIA_USER=your_username
MARIA_PASSWORD=your_password
MARIA_DATABASE=stock_data
```

## 사용법

```python
from maria import Maria

maria = Maria()
maria.get_chart_data()
```

## 진행 상황 표시

- 차트 종류: 1분봉, 일봉
- 종목코드
- 종목명
- 읽은 행수
- 처리된 종목/전체 종목
- 진행률

## 요구사항

- Windows OS (키움 OpenAPI는 Windows 전용)
- 키움증권 계좌
- 키움 OpenAPI 설치
- MariaDB 서버 (Synology NAS)

## 라이선스

MIT
