# main.py (최상위 루트 위치)
import flet as ft
# 💡 루트 기준이므로 src.controller에서 안전하게 불러옵니다.
from src.controller.oddsController import main_app

if __name__ == "__main__":
    # Flet 앱을 실행하며 컨트롤러의 메인 함수를 호출합니다.
    ft.app(target=main_app)