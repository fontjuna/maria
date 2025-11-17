"""
Maria 사용 예시
"""
from maria import Maria

# 기본 사용법
if __name__ == '__main__':
    maria = Maria()

    # 연결
    if maria.connect():
        # 방법 1: 전체 종목 수집 (코스피 + 코스닥)
        # maria.get_chart_data(market=None)

        # 방법 2: 코스피만 수집
        # maria.get_chart_data(market='0')

        # 방법 3: 코스닥만 수집
        # maria.get_chart_data(market='10')

        # 방법 4: 특정 종목만 수집
        target_codes = ['005930', '000660', '035420']  # 삼성전자, SK하이닉스, NAVER
        maria.get_chart_data(code_list=target_codes)

        # 방법 5: 사용자 정의 설정
        # maria.get_chart_data(
        #     market='0',           # 코스피
        #     minute_tick=3,        # 3분봉
        #     minute_count=1800,    # 분봉 1800개
        #     daily_count=1200      # 일봉 1200개
        # )

        # 연결 해제
        maria.disconnect()
