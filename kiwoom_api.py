"""
키움 OpenAPI 연결 모듈
"""
import sys
import time
import logging
from datetime import datetime
from PyQt5.QAxContainer import QAxWidget
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QEventLoop
import pythoncom
import config

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class KiwoomAPI:
    """키움 OpenAPI 래퍼 클래스"""

    def __init__(self):
        self.ocx = QAxWidget("KHOPENAPI.KHOpenAPICtrl.1")
        self.connected = False

        # TR 데이터 수신 관련
        self.tr_event_loop = None
        self.tr_data = []
        self.tr_remained = False

        # 요청 제한 (초당 5회)
        self.last_request_time = 0
        self.request_delay = config.REQUEST_DELAY

        # 시그널 연결
        self._connect_signals()

    def _connect_signals(self):
        """시그널 연결"""
        self.ocx.OnEventConnect.connect(self._on_event_connect)
        self.ocx.OnReceiveTrData.connect(self._on_receive_tr_data)

    def connect(self):
        """키움 서버 접속"""
        if self.connected:
            logging.info("이미 접속되어 있습니다.")
            return True

        logging.info("키움 서버 접속 시도...")
        self.ocx.dynamicCall("CommConnect()")

        # 접속 대기
        loop = QEventLoop()
        self.login_event_loop = loop
        loop.exec_()

        return self.connected

    def disconnect(self):
        """키움 서버 접속 해제"""
        if self.connected:
            self.ocx.dynamicCall("CommTerminate()")
            self.connected = False
            logging.info("키움 서버 접속 해제")

    def _on_event_connect(self, err_code):
        """접속 이벤트"""
        if err_code == 0:
            self.connected = True
            logging.info("키움 서버 접속 성공")
        else:
            self.connected = False
            logging.error(f"키움 서버 접속 실패: {err_code}")

        if hasattr(self, 'login_event_loop'):
            self.login_event_loop.exit()

    def _on_receive_tr_data(self, screen_no, rqname, trcode, record_name, next, unused1, unused2, unused3, unused4):
        """TR 데이터 수신"""
        try:
            # 데이터 개수 확인
            data_cnt = self.ocx.dynamicCall("GetRepeatCnt(QString, QString)", trcode, rqname)

            # 데이터 추출
            data_list = []
            for i in range(data_cnt):
                row = {}
                if trcode == "OPT10080":  # 분봉
                    row = {
                        '현재가': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "현재가").strip(),
                        '거래량': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "거래량").strip(),
                        '체결시간': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "체결시간").strip(),
                        '시가': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "시가").strip(),
                        '고가': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "고가").strip(),
                        '저가': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "저가").strip(),
                    }
                elif trcode == "OPT10081":  # 일봉
                    row = {
                        '현재가': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "현재가").strip(),
                        '거래량': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "거래량").strip(),
                        '일자': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "일자").strip(),
                        '시가': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "시가").strip(),
                        '고가': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "고가").strip(),
                        '저가': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "저가").strip(),
                        '거래대금': self.ocx.dynamicCall("GetCommData(QString, QString, int, QString)", trcode, rqname, i, "거래대금").strip(),
                    }
                data_list.append(row)

            self.tr_data = data_list

            # 연속 조회 여부
            self.tr_remained = (next == '2')

        except Exception as e:
            logging.error(f"TR 데이터 수신 오류: {e}")
            self.tr_data = []
            self.tr_remained = False

        # 이벤트 루프 종료
        if self.tr_event_loop:
            self.tr_event_loop.exit()

    def _wait_for_request(self):
        """요청 대기 (속도 제한)"""
        current_time = time.time()
        elapsed = current_time - self.last_request_time

        if elapsed < self.request_delay:
            wait_time = self.request_delay - elapsed
            time.sleep(wait_time)

        self.last_request_time = time.time()

    def get_minute_chart(self, code, tick=1, count=900):
        """
        분봉 차트 데이터 조회

        Args:
            code: 종목코드
            tick: 분봉 단위 (1, 3, 5, 10, 15, 30, 60)
            count: 조회할 데이터 개수

        Returns:
            list: 차트 데이터 리스트
        """
        all_data = []
        next_code = 0

        while True:
            self._wait_for_request()

            # 입력값 설정
            self.ocx.dynamicCall("SetInputValue(QString, QString)", "종목코드", code)
            self.ocx.dynamicCall("SetInputValue(QString, QString)", "틱범위", str(tick))
            self.ocx.dynamicCall("SetInputValue(QString, QString)", "수정주가구분", "1")

            # TR 요청
            self.tr_event_loop = QEventLoop()
            ret = self.ocx.dynamicCall("CommRqData(QString, QString, int, QString)",
                                       "분봉차트", "OPT10080", next_code, "9120")

            if ret != 0:
                logging.error(f"분봉 차트 조회 실패: {code}, ret={ret}")
                break

            # 응답 대기
            self.tr_event_loop.exec_()

            # 데이터 추가
            all_data.extend(self.tr_data)

            # 연속 조회 체크
            if not self.tr_remained or len(all_data) >= count:
                break

            next_code = 2

        return all_data[:count]

    def get_daily_chart(self, code, count=600):
        """
        일봉 차트 데이터 조회

        Args:
            code: 종목코드
            count: 조회할 데이터 개수

        Returns:
            list: 차트 데이터 리스트
        """
        all_data = []
        next_code = 0
        date = datetime.now().strftime('%Y%m%d')

        while True:
            self._wait_for_request()

            # 입력값 설정
            self.ocx.dynamicCall("SetInputValue(QString, QString)", "종목코드", code)
            self.ocx.dynamicCall("SetInputValue(QString, QString)", "기준일자", date)
            self.ocx.dynamicCall("SetInputValue(QString, QString)", "수정주가구분", "1")

            # TR 요청
            self.tr_event_loop = QEventLoop()
            ret = self.ocx.dynamicCall("CommRqData(QString, QString, int, QString)",
                                       "일봉차트", "OPT10081", next_code, "9130")

            if ret != 0:
                logging.error(f"일봉 차트 조회 실패: {code}, ret={ret}")
                break

            # 응답 대기
            self.tr_event_loop.exec_()

            # 데이터 추가
            all_data.extend(self.tr_data)

            # 연속 조회 체크
            if not self.tr_remained or len(all_data) >= count:
                break

            next_code = 2

        return all_data[:count]

    def get_code_list(self, market='0'):
        """
        종목 코드 리스트 조회

        Args:
            market: 시장 구분 (0:코스피, 10:코스닥)

        Returns:
            list: 종목코드 리스트
        """
        code_list = self.ocx.dynamicCall("GetCodeListByMarket(QString)", market)
        codes = code_list.split(';')
        return [code for code in codes if code]

    def get_master_code_name(self, code):
        """
        종목명 조회

        Args:
            code: 종목코드

        Returns:
            str: 종목명
        """
        return self.ocx.dynamicCall("GetMasterCodeName(QString)", code)
