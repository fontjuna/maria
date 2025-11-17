"""
설정 파일
"""
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# MariaDB 설정
MARIA_HOST = os.getenv('MARIA_HOST', 'localhost')
MARIA_PORT = int(os.getenv('MARIA_PORT', 3306))
MARIA_USER = os.getenv('MARIA_USER', 'root')
MARIA_PASSWORD = os.getenv('MARIA_PASSWORD', '')
MARIA_DATABASE = os.getenv('MARIA_DATABASE', 'stock_data')

# 키움 API 설정
KIWOOM_ACCOUNT = os.getenv('KIWOOM_ACCOUNT', '')

# 차트 설정
CHART_TYPES = {
    'minute': {
        'name': '1분봉',
        'code': '1',
        'trcode': 'opt10080'
    },
    'daily': {
        'name': '일봉',
        'code': 'D',
        'trcode': 'opt10081'
    }
}

# 요청 제한
REQUEST_DELAY = 0.2  # 초당 5회 제한
REQUEST_PER_HOUR = 1000  # 시간당 1000회 제한

# 로그 설정
LOG_LEVEL = 'INFO'
LOG_FILE = 'maria.log'
