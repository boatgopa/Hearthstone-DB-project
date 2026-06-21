import json
import os

# 현재 위치(src/init_db.py)에서 한 단계 위(hearthstone_cal)로 나간 뒤 data 폴더 접근
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data_path = os.path.join(base_dir, 'data', 'cards.json')
output_path = os.path.join(base_dir, 'data', 'filtered_cards.json')

# 확장팩 매핑
EXPANSION_MAP = {
    "모두": "모두", 
    "핵심": "CORE", 
    "시간의 길 너머로": "TIME_TRAVEL", 
    "대격변": "CATACLYSM", 
    "운고로의 잃어버린 도시": "THE_LOST_CITY", 
    "에메랄드의 꿈속으로": "EMERALD_DREAM", 
    "이벤트": "EVENT"
}

def filter_my_cards():
    # 타겟 확장팩 코드 리스트 (Value들만 추출)
    target_sets = [val for val in EXPANSION_MAP.values() if val != "모두"]
    
    print(f"데이터 경로 확인: {data_path}")
    
    if not os.path.exists(data_path):
        print(f"에러: {data_path} 파일을 찾을 수 없습니다. 경로를 확인하세요.")
        return

    # JSON 파일 로드
    with open(data_path, 'r', encoding='utf-8') as f:
        cards = json.load(f)

    # 타겟 확장팩에 해당하는 카드만 필터링
    # card.get('set')이 target_sets 리스트에 포함되어 있는지 확인
    filtered_cards = [card for card in cards if card.get('set') in target_sets]

    # 결과 저장 (data 폴더 내에 저장)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(filtered_cards, f, ensure_ascii=False, indent=4)

    print(f"성공! 총 {len(filtered_cards)}개의 카드를 추출했습니다.")
    print(f"저장 위치: {output_path}")

if __name__ == "__main__":
    filter_my_cards()