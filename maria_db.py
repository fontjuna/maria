"""
MariaDB 연결 및 데이터 저장 모듈
"""
import pymysql
import logging
from datetime import datetime
import config

class MariaDB:
    """MariaDB 연결 및 데이터 관리 클래스"""

    def __init__(self):
        self.connection = None
        self.cursor = None

    def connect(self):
        """MariaDB 연결"""
        try:
            self.connection = pymysql.connect(
                host=config.MARIA_HOST,
                port=config.MARIA_PORT,
                user=config.MARIA_USER,
                password=config.MARIA_PASSWORD,
                database=config.MARIA_DATABASE,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            self.cursor = self.connection.cursor()
            logging.info("MariaDB 연결 성공")
            return True
        except Exception as e:
            logging.error(f"MariaDB 연결 실패: {e}")
            return False

    def disconnect(self):
        """MariaDB 연결 해제"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        logging.info("MariaDB 연결 해제")

    def create_tables(self):
        """테이블 생성"""
        try:
            # 분봉 테이블
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS minute_chart (
                    id BIGINT AUTO_INCREMENT PRIMARY KEY,
                    종목코드 VARCHAR(10) NOT NULL,
                    종목명 VARCHAR(100),
                    체결시간 DATETIME NOT NULL,
                    시가 INT NOT NULL,
                    고가 INT NOT NULL,
                    저가 INT NOT NULL,
                    현재가 INT NOT NULL,
                    거래량 BIGINT NOT NULL,
                    틱범위 INT DEFAULT 1,
                    수집일시 DATETIME DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_code_time (종목코드, 체결시간),
                    UNIQUE KEY unique_chart (종목코드, 체결시간, 틱범위)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            # 일봉 테이블
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS daily_chart (
                    id BIGINT AUTO_INCREMENT PRIMARY KEY,
                    종목코드 VARCHAR(10) NOT NULL,
                    종목명 VARCHAR(100),
                    일자 DATE NOT NULL,
                    시가 INT NOT NULL,
                    고가 INT NOT NULL,
                    저가 INT NOT NULL,
                    현재가 INT NOT NULL,
                    거래량 BIGINT NOT NULL,
                    거래대금 BIGINT,
                    수집일시 DATETIME DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_code_date (종목코드, 일자),
                    UNIQUE KEY unique_chart (종목코드, 일자)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)

            self.connection.commit()
            logging.info("테이블 생성 완료")
            return True
        except Exception as e:
            logging.error(f"테이블 생성 실패: {e}")
            self.connection.rollback()
            return False

    def insert_minute_chart(self, data_list, code_name, tick=1):
        """
        분봉 데이터 저장

        Args:
            data_list: 차트 데이터 리스트
            code_name: 종목명
            tick: 분봉 단위
        """
        if not data_list:
            return 0

        try:
            sql = """
                INSERT INTO minute_chart
                (종목코드, 종목명, 체결시간, 시가, 고가, 저가, 현재가, 거래량, 틱범위)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                시가 = VALUES(시가),
                고가 = VALUES(고가),
                저가 = VALUES(저가),
                현재가 = VALUES(현재가),
                거래량 = VALUES(거래량),
                수집일시 = CURRENT_TIMESTAMP
            """

            insert_count = 0
            for row in data_list:
                try:
                    # 데이터 정제
                    code = row.get('종목코드', '')
                    datetime_str = row.get('체결시간', '')

                    # 체결시간 변환 (YYYYMMDDHHmmss -> datetime)
                    chart_time = datetime.strptime(datetime_str, '%Y%m%d%H%M%S')

                    # 가격 데이터 (부호 제거 및 정수 변환)
                    open_price = abs(int(row.get('시가', 0)))
                    high_price = abs(int(row.get('고가', 0)))
                    low_price = abs(int(row.get('저가', 0)))
                    close_price = abs(int(row.get('현재가', 0)))
                    volume = abs(int(row.get('거래량', 0)))

                    self.cursor.execute(sql, (
                        code, code_name, chart_time,
                        open_price, high_price, low_price, close_price,
                        volume, tick
                    ))
                    insert_count += 1

                except Exception as e:
                    logging.warning(f"분봉 데이터 삽입 실패: {row}, {e}")
                    continue

            self.connection.commit()
            return insert_count

        except Exception as e:
            logging.error(f"분봉 데이터 저장 실패: {e}")
            self.connection.rollback()
            return 0

    def insert_daily_chart(self, data_list, code_name):
        """
        일봉 데이터 저장

        Args:
            data_list: 차트 데이터 리스트
            code_name: 종목명
        """
        if not data_list:
            return 0

        try:
            sql = """
                INSERT INTO daily_chart
                (종목코드, 종목명, 일자, 시가, 고가, 저가, 현재가, 거래량, 거래대금)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                시가 = VALUES(시가),
                고가 = VALUES(고가),
                저가 = VALUES(저가),
                현재가 = VALUES(현재가),
                거래량 = VALUES(거래량),
                거래대금 = VALUES(거래대금),
                수집일시 = CURRENT_TIMESTAMP
            """

            insert_count = 0
            for row in data_list:
                try:
                    # 데이터 정제
                    code = row.get('종목코드', '')
                    date_str = row.get('일자', '')

                    # 일자 변환 (YYYYMMDD -> date)
                    chart_date = datetime.strptime(date_str, '%Y%m%d').date()

                    # 가격 데이터 (부호 제거 및 정수 변환)
                    open_price = abs(int(row.get('시가', 0)))
                    high_price = abs(int(row.get('고가', 0)))
                    low_price = abs(int(row.get('저가', 0)))
                    close_price = abs(int(row.get('현재가', 0)))
                    volume = abs(int(row.get('거래량', 0)))
                    amount = abs(int(row.get('거래대금', 0)))

                    self.cursor.execute(sql, (
                        code, code_name, chart_date,
                        open_price, high_price, low_price, close_price,
                        volume, amount
                    ))
                    insert_count += 1

                except Exception as e:
                    logging.warning(f"일봉 데이터 삽입 실패: {row}, {e}")
                    continue

            self.connection.commit()
            return insert_count

        except Exception as e:
            logging.error(f"일봉 데이터 저장 실패: {e}")
            self.connection.rollback()
            return 0
