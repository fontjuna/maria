"""
Maria - 키움 차트 데이터 수집기
"""
import sys
import logging
from datetime import datetime
from PyQt5.QtWidgets import QApplication
from kiwoom_api import KiwoomAPI
from maria_db import MariaDB
import config

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)


class Maria:
    """메인 클래스"""

    def __init__(self):
        """초기화"""
        # QApplication 생성 (키움 API에 필요)
        if not QApplication.instance():
            self.app = QApplication(sys.argv)
        else:
            self.app = QApplication.instance()

        # 키움 API 초기화
        self.kiwoom = KiwoomAPI()

        # MariaDB 초기화
        self.maria_db = MariaDB()

        # 진행 상황 통계
        self.stats = {
            'total_codes': 0,
            'processed_codes': 0,
            'minute_rows': 0,
            'daily_rows': 0,
            'errors': 0
        }

    def connect(self):
        """키움 및 MariaDB 연결"""
        logging.info("=" * 80)
        logging.info("Maria 시작")
        logging.info("=" * 80)

        # 키움 API 연결
        if not self.kiwoom.connect():
            logging.error("키움 API 연결 실패")
            return False

        # MariaDB 연결
        if not self.maria_db.connect():
            logging.error("MariaDB 연결 실패")
            return False

        # 테이블 생성
        if not self.maria_db.create_tables():
            logging.error("테이블 생성 실패")
            return False

        logging.info("연결 완료")
        return True

    def disconnect(self):
        """연결 해제"""
        self.kiwoom.disconnect()
        self.maria_db.disconnect()
        logging.info("연결 해제 완료")

    def print_progress(self, chart_type, code, code_name, rows):
        """
        진행 상황 출력

        Args:
            chart_type: 차트 종류 (1분봉, 일봉)
            code: 종목코드
            code_name: 종목명
            rows: 읽은 행수
        """
        processed = self.stats['processed_codes']
        total = self.stats['total_codes']
        percent = (processed / total * 100) if total > 0 else 0

        logging.info(
            f"[{chart_type}] {code} {code_name:20s} | "
            f"읽은행수: {rows:5d} | "
            f"처리된종목: {processed}/{total} ({percent:.1f}%) | "
            f"분봉누적: {self.stats['minute_rows']:7d} | "
            f"일봉누적: {self.stats['daily_rows']:7d}"
        )

    def get_chart_data(self, market='0', code_list=None, minute_tick=1, minute_count=900, daily_count=600):
        """
        차트 데이터 수집

        Args:
            market: 시장 구분 (0:코스피, 10:코스닥, None:전체)
            code_list: 종목코드 리스트 (None이면 전체 종목)
            minute_tick: 분봉 단위 (1, 3, 5, 10, 15, 30, 60)
            minute_count: 분봉 조회 개수
            daily_count: 일봉 조회 개수
        """
        try:
            # 종목 리스트 가져오기
            if code_list is None:
                if market is None:
                    # 코스피 + 코스닥
                    kospi_codes = self.kiwoom.get_code_list('0')
                    kosdaq_codes = self.kiwoom.get_code_list('10')
                    code_list = kospi_codes + kosdaq_codes
                else:
                    code_list = self.kiwoom.get_code_list(market)

            self.stats['total_codes'] = len(code_list)
            logging.info(f"전체 종목 수: {self.stats['total_codes']}")

            # 각 종목별 처리
            for code in code_list:
                try:
                    # 종목명 조회
                    code_name = self.kiwoom.get_master_code_name(code)

                    # 1분봉 차트 데이터 가져오기
                    minute_data = self.kiwoom.get_minute_chart(code, tick=minute_tick, count=minute_count)

                    if minute_data:
                        # 종목코드 추가
                        for row in minute_data:
                            row['종목코드'] = code

                        # DB 저장
                        inserted = self.maria_db.insert_minute_chart(minute_data, code_name, tick=minute_tick)
                        self.stats['minute_rows'] += inserted

                        # 진행 상황 출력
                        self.print_progress(f'{minute_tick}분봉', code, code_name, len(minute_data))

                    # 일봉 차트 데이터 가져오기
                    daily_data = self.kiwoom.get_daily_chart(code, count=daily_count)

                    if daily_data:
                        # 종목코드 추가
                        for row in daily_data:
                            row['종목코드'] = code

                        # DB 저장
                        inserted = self.maria_db.insert_daily_chart(daily_data, code_name)
                        self.stats['daily_rows'] += inserted

                        # 진행 상황 출력
                        self.print_progress('일봉', code, code_name, len(daily_data))

                    # 처리된 종목 수 증가
                    self.stats['processed_codes'] += 1

                except Exception as e:
                    logging.error(f"종목 처리 실패: {code}, {e}")
                    self.stats['errors'] += 1
                    continue

            # 최종 통계
            logging.info("=" * 80)
            logging.info("수집 완료")
            logging.info(f"처리된 종목: {self.stats['processed_codes']}/{self.stats['total_codes']}")
            logging.info(f"분봉 데이터: {self.stats['minute_rows']} 행")
            logging.info(f"일봉 데이터: {self.stats['daily_rows']} 행")
            logging.info(f"오류 발생: {self.stats['errors']} 건")
            logging.info("=" * 80)

        except Exception as e:
            logging.error(f"차트 데이터 수집 실패: {e}")

    def run(self):
        """실행"""
        if not self.connect():
            return

        try:
            # 차트 데이터 수집
            self.get_chart_data()

        finally:
            self.disconnect()


if __name__ == '__main__':
    maria = Maria()
    maria.run()
