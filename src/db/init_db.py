import duckdb
import json
import os

# 경로 설정
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
db_path = os.path.join(base_dir, 'data', 'hearthstone.db')
json_path = os.path.join(base_dir, 'data', 'filtered_cards.json')

def init_db():
    # [안전 조치] 기존 파일이 있다면 강제 삭제 (DB 툴 연결 종료 필수)
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("기존 DB 파일 삭제 완료.")
        except Exception as e:
            print(f"파일을 삭제할 수 없습니다. DB 툴(DBeaver 등)을 완전히 종료하세요: {e}")
            return

    # DuckDB 연결
    con = duckdb.connect(db_path)
    cur = con.cursor()

    # 1. 테이블 초기화
    # 참조 관계(연결 테이블)를 먼저 삭제 후 메인 테이블 삭제
    tables = [
        "card_keyword", "card_class", "card_school", "card_tribe",
        "card", "keyword", "class", "school", "tribe"
    ]
    for table in tables:
        cur.execute(f"DROP TABLE IF EXISTS {table}")

    # 2. 메인 카드 테이블 생성 (요청하신 순서 준수)
    cur.execute("""
        CREATE TABLE card (
            card_id VARCHAR PRIMARY KEY,
            name VARCHAR,
            expansion VARCHAR,
            rarity VARCHAR,
            type VARCHAR,
            cost INTEGER,
            attack INTEGER,
            health INTEGER,
            imageUrl VARCHAR
        )
    """)

    # 3. 마스터 테이블 생성
    cur.execute("CREATE TABLE keyword (keyword_id INTEGER PRIMARY KEY, name VARCHAR)")
    cur.execute("CREATE TABLE class (class_id INTEGER PRIMARY KEY, name VARCHAR)")
    cur.execute("CREATE TABLE school (school_id INTEGER PRIMARY KEY, name VARCHAR)")
    cur.execute("CREATE TABLE tribe (tribe_id INTEGER PRIMARY KEY, name VARCHAR)")
    
    # 4. 연결 테이블 생성
    cur.execute("CREATE TABLE card_keyword (card_id VARCHAR, keyword_id INTEGER)")
    cur.execute("CREATE TABLE card_class (card_id VARCHAR, class_id INTEGER)")
    cur.execute("CREATE TABLE card_school (card_id VARCHAR, school_id INTEGER)")
    cur.execute("CREATE TABLE card_tribe (card_id VARCHAR, tribe_id INTEGER)")

    # 5. 데이터 적재
    with open(json_path, 'r', encoding='utf-8') as f:
        cards = json.load(f)

    master_data = {"keyword": {}, "class": {}, "school": {}, "tribe": {}}
    
    def get_or_create_id(category, name):
        if name not in master_data[category]:
            new_id = len(master_data[category]) + 1
            master_data[category][name] = new_id
            cur.execute(f"INSERT INTO {category} VALUES (?, ?)", (new_id, name))
        return master_data[category][name]

    for card in cards:
        card_id = card.get('id')
        # 규칙에 따라 URL 생성
        image_url = f"https://art.hearthstonejson.com/v1/render/latest/koKR/512x/{card_id}.png"
        
        # 카드 기본 정보 삽입
        cur.execute("""
            INSERT INTO card VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            card_id, 
            card.get('name'), 
            card.get('set'), 
            card.get('rarity'), 
            card.get('type'), 
            card.get('cost', 0), 
            card.get('attack', 0), 
            card.get('health', 0), 
            image_url
        ))
        
        # 연결 테이블 데이터 삽입
        for m in card.get('mechanics', []):
            cur.execute("INSERT INTO card_keyword VALUES (?, ?)", (card_id, get_or_create_id("keyword", m)))
        
        if card.get('cardClass'):
            cur.execute("INSERT INTO card_class VALUES (?, ?)", (card_id, get_or_create_id("class", card.get('cardClass'))))
            
        if card.get('spellSchool'):
            cur.execute("INSERT INTO card_school VALUES (?, ?)", (card_id, get_or_create_id("school", card.get('spellSchool'))))
            
        for r in card.get('races', []):
            cur.execute("INSERT INTO card_tribe VALUES (?, ?)", (card_id, get_or_create_id("tribe", r)))
        
    con.commit()
    con.close()
    print("성공: 데이터베이스 생성이 완료되었습니다.")

if __name__ == "__main__":
    init_db()