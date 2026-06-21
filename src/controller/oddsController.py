import flet as ft
from src.repository.repository import get_dynamic_card_pool
from src.etc.constants import RARITY_MAP, TYPE_MAP, CLASS_MAP, EXPANSION_MAP, KEYWORD_MAP
from src.service.calculator import ProbabilityCalculator

# ==========================================
# 1. 메인 화면 컴포넌트
# ==========================================
class MainScreen(ft.Container):
    def __init__(self, on_start_click):
        super().__init__(alignment=ft.Alignment(0, 0), expand=True)
        self.content = ft.Column([
            ft.Text("🔮 하스스톤 행운 측정기", size=32, weight="bold"),
            ft.Container(height=20),
            ft.ElevatedButton(
                content=ft.Text("카드 선택하기 ➔", size=18, weight="bold"),
                width=250,
                height=60,
                on_click=on_start_click
            )
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER)


# ==========================================
# 2. 최종 계산 완료 화면 컴포넌트
# ==========================================
class ResultScreen(ft.Container):
    def __init__(self, selected_cards, final_probability, on_reset_click):
        super().__init__(padding=30, expand=True)

        comparisons = [
        ("1년에 한번 벼락 맞을 확률", 0.00066),
        ("로열 스트레이트 플러시 확률", 0.0001539),
        ("살면서 운석에 맞을 확률", 0.00006),
        ("로또 1등 당첨 확률", 0.0000122),
        ]
        
        prob_percent = final_probability * 100
        
        self.content = ft.Column([
            ft.Text("📊 최종 확률 계산 완료", size=28, weight="bold", color="green"),
            ft.Text(f"총 {len(selected_cards)}개의 카드가 선택되었습니다.", size=16),
            ft.Divider(),
            
            ft.Container(
                content=ft.Column([
                    ft.Text("당신이 당첨된 확률은....", size=14, color="black"),
                    ft.Text(f"{prob_percent:.11f}% 입니다!!", size=40, weight="bold", color="blue"),
                    ft.Divider(),
                    *[ft.Text(f"{name} : {val:.6f}%", size=12, color="gray") for name, val in comparisons]
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor="blue200",
                padding=20,
                border_radius=10,
                alignment=ft.Alignment(0,0)
            ),
            
            ft.Divider(),
            ft.Text(" 선택된 카드 및 당시 조건 확률 리스트:", size=18, weight="bold"),
            
            ft.Column([
                ft.Text(
                    f"• {c['name']} (당시 조건 카드 수: {c['pool_size']}개 / 선택 확률: {c['step_prob']*100:.2f}%)", 
                    size=14
                ) for c in selected_cards
            ], scroll=ft.ScrollMode.AUTO, expand=True),
            
            ft.Divider(),
            ft.ElevatedButton("처음으로 돌아가기", on_click=on_reset_click, height=50)
        ], expand=True)


# ==========================================
# 3. 카드 검색 & 선택 화면 컴포넌트
# ==========================================
class CardSearchScreen(ft.Container):
    def __init__(self, on_card_select):
        super().__init__(expand=True)
        self.on_card_select = on_card_select
        
        self.cards = []
        self.filters = {
            "name": "", "expansion": [], "rarity": [], "type": [], "cost": [],
            "class": [], "keyword": [], "school": [], "tribe": [], "attack": [], "health": []
        }

        self.txt_search = ft.TextField(label="카드 이름 입력", width=300, on_submit=self.on_text_search)
        
        self.options_data = {
            "expansion": [k for k in EXPANSION_MAP.keys() if k != "모두"],
            "rarity": [k for k in RARITY_MAP.keys() if k != "모두"],
            "type": [k for k in TYPE_MAP.keys() if k != "모두"],
            "cost": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10+"],
            "class": [k for k in CLASS_MAP.keys() if k != "모두"],
            "keyword": [k for k in KEYWORD_MAP.keys() if k != "모두"],
            "school": ["비전", "화염", "냉기", "신성", "암흑", "자연", "지옥"],
            "tribe": ["멀록", "악마", "기계", "야수", "해적", "토템", "용족", "정령", "언데드", "가시멧돼지", "나가"],
            "attack": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10+"],
            "health": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10+"]
        }

        self.filter_buttons = {}
        for key in self.options_data.keys():
            label_kor = {
                "expansion": "세트", "rarity": "희귀도", "type": "유형", "cost": "비용",
                "class": "직업", "keyword": "키워드", "school": "주문 계열", "tribe": "종족",
                "attack": "공격력", "health": "생명력"
            }[key]
            
            self.filter_buttons[key] = ft.Chip(
                label=ft.Text(f"{label_kor}: 모두"),
                on_click=self.make_open_dialog_handler(key, label_kor)
            )

        self.btn_search = ft.ElevatedButton(
            content=ft.Text("조건 검색", weight="bold"), height=45, on_click=self.on_filter_search
        )

        self.lbl_status = ft.Text(value="원하는 조건을 선택한 후 검색 버튼을 눌러주세요.")
        self.grid = ft.GridView(expand=True, max_extent=250, spacing=80, run_spacing=60)

        self.content = ft.Column([
            ft.Text("🃏 하스스톤 카드 검색", size=24, weight="bold"),
            ft.Row([self.txt_search]),

            ft.Row([
                self.filter_buttons["expansion"], self.filter_buttons["rarity"], self.filter_buttons["type"], 
                self.filter_buttons["cost"], self.filter_buttons["class"], self.filter_buttons["keyword"], 
                self.filter_buttons["school"], self.filter_buttons["tribe"], self.filter_buttons["attack"], 
                self.filter_buttons["health"],
                self.btn_search
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER, wrap=True),
            self.lbl_status,
            self.grid
        ], expand=True)

    def load_initial_data(self):
        self.refresh_data()

    def make_open_dialog_handler(self, key, label_kor):
        def open_dialog(e):
            checkboxes = []
            for opt in self.options_data[key]:
                is_checked = opt in self.filters[key]
                checkboxes.append(ft.Checkbox(label=opt, value=is_checked))
            
            def save_selection(se):
                selected_items = [cb.label for cb in checkboxes if cb.value]
                self.filters[key] = selected_items
                
                if selected_items:
                    self.filter_buttons[key].label.value = f"{label_kor}: {', '.join(selected_items)}"
                    self.filter_buttons[key].selected = True
                else:
                    self.filter_buttons[key].label.value = f"{label_kor}: 모두"
                    self.filter_buttons[key].selected = False
                
                dialog.open = False
                self.page.update()

            dialog = ft.AlertDialog(
                title=ft.Text(f"{label_kor} 다중 선택"),
                content=ft.Container(
                    content=ft.Column(checkboxes, scroll=ft.ScrollMode.AUTO, tight=True), width=300, height=400
                ),
                actions=[
                    ft.TextButton("확인", on_click=save_selection),
                    ft.TextButton("취소", on_click=lambda se: setattr(dialog, 'open', False) or self.page.update())
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
            self.page.overlay.append(dialog)
            dialog.open = True
            self.page.update()
            
        return open_dialog

    def on_filter_search(self, e):
        self.filters["name"] = ""
        self.txt_search.value = ""
        self.txt_search.update()
        self.refresh_data()
    
    def on_text_search(self, e):
        for key in self.filters:
            if key != "name": 
                self.filters[key] = []
                if key in self.filter_buttons:
                    label_kor = {
                        "expansion": "세트", "rarity": "희귀도", "type": "유형", "cost": "비용",
                        "class": "직업", "keyword": "키워드", "school": "주문 속성", "tribe": "종족",
                        "attack": "공격력", "health": "생명력"
                    }.get(key, key)

                    self.filter_buttons[key].label.value = f"{label_kor}: 모두"
                    self.filter_buttons[key].selected = False
        
        self.filters["name"] = self.txt_search.value
        self.refresh_data()
        self.page.update()

    def refresh_data(self):
        self.cards = get_dynamic_card_pool(**self.filters)
        self.render_grid()
        self.update()

    def render_grid(self):
        self.grid.controls.clear()

        for c in self.cards:
            self.grid.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Image(src=c["img"], fit="contain", gapless_playback=True),
                    ]),
                    on_click=lambda e, card=c, count=len(self.cards): self.on_card_select(card, count)
                )
            )

        for _ in range(6):
            self.grid.controls.append(ft.Container(height=120, width=160))

        self.lbl_status.value = f"검색 완료: {len(self.cards)}개의 카드를 찾았습니다."
        self.update()


# ==========================================
# 4. 최상위 APP 관리자
# ==========================================
class HearthstoneApp(ft.Container):
    def __init__(self):
        super().__init__(expand=True)
        self.calculator = ProbabilityCalculator()
        
        self.view_container = ft.Column(expand=True)
        self.content = self.view_container
        
        self.main_screen = MainScreen(on_start_click=self.go_to_search)
        self.view_container.controls.append(self.main_screen)

    def go_to_search(self, e=None):
        self.view_container.controls.clear()
        self.search_screen = CardSearchScreen(on_card_select=self.handle_card_selection)
        self.view_container.controls.append(self.search_screen)
        self.update()
        self.search_screen.load_initial_data()

    def handle_card_selection(self, card, pool_size):
        # 💡 계산기 모듈을 통해 카드 정보를 임시 연산 및 가공받음
        # 팝업 알림창에 띄우기 위해 리턴값을 잠시 활용합니다.
        temp_data = {
            "name": card.get("name", "알 수 없는 카드"),
            "pool_size": pool_size if pool_size > 0 else 1,
            "step_prob": 1.0 / (pool_size if pool_size > 0 else 1)
        }
        
        def choose_add_more(e):
            # 💡 계산기에 최종 추가 기록
            count = int(gen_dropdown.value)

            self.calculator.add_card(card, pool_size, count)
            dialog.open = False
            self.page.update()
            self.go_to_search() 

        def choose_complete(e, count):
            # 💡 계산기에 최종 추가 기록
            self.calculator.add_card(card, pool_size, count)
            dialog.open = False
            
            # 💡 계산기 파일로부터 최종 누적 확률과 리스트를 받아옴
            final_prob = self.calculator.calculate_final_probability()
            basket_items = self.calculator.get_basket()
            
            # 결과 화면 전환
            self.view_container.controls.clear()
            self.view_container.controls.append(
                ResultScreen(selected_cards=basket_items, final_probability=final_prob, on_reset_click=self.reset_all)
            )
            self.page.update()

        gen_dropdown = ft.Dropdown(
            label="생성하는 개수",
            value="1",
            options=[ft.dropdown.Option(str(i)) for i in range(1,11)],
            width = 150
        )

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("🃏 카드 선택 및 확률 확인"),
            content=ft.Column([
            ft.Text(f"'{temp_data['name']}' 카드를 선택하셨습니다."),
            ft.Text(f"현재 조건식 카드 수: {temp_data['pool_size']}개"),
            gen_dropdown, # 여기서 직접 선택
            ft.Text("진행하시겠습니까?")
            ], tight=True),

            actions=[
                ft.ElevatedButton("🔄 카드 추가 선택", on_click=choose_add_more, color="blue"),
                ft.ElevatedButton("✅ 계산 완료", on_click=lambda e: choose_complete(e, int(gen_dropdown.value)), color="green"),
                ft.TextButton("❌ 취소", on_click=lambda e: setattr(dialog, 'open', False) or self.page.update())
            ],
            actions_alignment=ft.MainAxisAlignment.CENTER
        )
        
        self.page.overlay.append(dialog)
        dialog.open = True
        self.page.update()

    def reset_all(self, e):
        """계산기 초기화 후 메인 화면 복귀"""
        # 💡 계산기 내부 리셋 메서드 호출
        self.calculator.clear()
        self.view_container.controls.clear()
        self.view_container.controls.append(self.main_screen)
        self.update()


def main_app(page: ft.Page):
    page.title = "하스스톤 행운 계산기"
    page.window_width = 1500
    page.window_height = 900
    page.add(HearthstoneApp())