import duckdb
# 💡 [수정] SCHOOL_MAP과 TRIBE_MAP을 constants에서 불러옵니다.
from src.etc.constants import EXPANSION_MAP, RARITY_MAP, TYPE_MAP, CLASS_MAP, KEYWORD_MAP, SCHOOL_MAP, TRIBE_MAP

DB_PATH = "data/hearthstone.db"

def get_dynamic_card_pool(**filters):
    con = duckdb.connect(DB_PATH)
    cursor = con.cursor()

    # 기본 SELECT 절
    query = "SELECT DISTINCT c.card_id, c.name, c.imageUrl, c.cost, c.expansion, c.rarity, c.type FROM card c"
    joins = []
    wheres = ["1=1"]
    params = []

    # 1. 이름 검색 (텍스트)
    if filters.get("name"):
        wheres.append("c.name LIKE ?")
        params.append(f"%{filters['name']}%")

    # 2. 기본 속성 다중 필터링 (세트, 희귀도, 유형)
    filter_mapping = {
        "expansion": EXPANSION_MAP,
        "rarity": RARITY_MAP,
        "type": TYPE_MAP
    }
    
    for key, mapping in filter_mapping.items():
        vals = filters.get(key, [])
        if vals:
            db_vals = [mapping.get(v, v) for v in vals]
            placeholders = ", ".join(["?"] * len(db_vals))
            wheres.append(f"c.{key} IN ({placeholders})")
            params.extend(db_vals)

    # 3. 마나 비용(cost) 다중 필터링
    cost_vals = filters.get("cost", [])
    if cost_vals:
        cost_wheres = []
        for cv in cost_vals:
            if cv == "10+":
                cost_wheres.append("c.cost >= 10")
            else:
                cost_wheres.append("c.cost = ?")
                params.append(int(cv))
        if cost_wheres:
            wheres.append(f"({ ' OR '.join(cost_wheres) })")

    # 4. 공격력(attack) 및 생명력(health) 다중 필터링
    for stat in ["attack", "health"]:
        stat_vals = filters.get(stat, [])
        if stat_vals:
            stat_wheres = []
            for sv in stat_vals:
                if sv == "10+":
                    stat_wheres.append(f"c.{stat} >= 10")
                else:
                    stat_wheres.append(f"c.{stat} = ?")
                    params.append(int(sv))
            if stat_wheres:
                wheres.append(f"({ ' OR '.join(stat_wheres) })")

    # 5. 다대다 관계 테이블 JOIN 및 IN 필터링 - 직업 (card_class ➔ class)
    class_vals = filters.get("class", [])
    if class_vals:
        db_classes = [CLASS_MAP.get(cl, cl) for cl in class_vals]
        joins.append("JOIN card_class cc ON c.card_id = cc.card_id JOIN class cl ON cc.class_id = cl.class_id")
        placeholders = ", ".join(["?"] * len(db_classes))
        wheres.append(f"cl.name IN ({placeholders})")
        params.extend(db_classes)

    # 6. 다대다 관계 테이블 JOIN 및 IN 필터링 - 키워드 (card_keyword ➔ keyword)
    keyword_vals = filters.get("keyword", [])
    if keyword_vals:
        db_keywords = [KEYWORD_MAP.get(kw, kw) for kw in keyword_vals]
        joins.append("JOIN card_keyword ck ON c.card_id = ck.card_id JOIN keyword kw ON ck.keyword_id = kw.keyword_id")
        placeholders = ", ".join(["?"] * len(db_keywords))
        wheres.append(f"kw.name IN ({placeholders})")
        params.extend(db_keywords)

    # 7. 💡 [수정] 다대다 관계 테이블 JOIN 및 IN 필터링 - 주문 계열 (card_school ➔ school)
    school_vals = filters.get("school", [])
    if school_vals:
        # 한국어를 DB용 영문 대문자로 변환 (예: "비전" ➔ "ARCANE")
        db_schools = [SCHOOL_MAP.get(s, s) for s in school_vals]
        joins.append("JOIN card_school cs ON c.card_id = cs.card_id JOIN school s ON cs.school_id = s.school_id")
        placeholders = ", ".join(["?"] * len(db_schools))
        wheres.append(f"s.name IN ({placeholders})")
        params.extend(db_schools)

    # 8. 💡 [수정] 다대다 관계 테이블 JOIN 및 IN 필터링 - 종족 (card_tribe ➔ tribe)
    tribe_vals = filters.get("tribe", [])
    if tribe_vals:
        # 한국어를 DB용 영문 대문자로 변환 (예: "야수" ➔ "BEAST")
        db_tribes = [TRIBE_MAP.get(t, t) for t in tribe_vals]
        joins.append("JOIN card_tribe ct ON c.card_id = ct.card_id JOIN tribe t ON ct.tribe_id = t.tribe_id")
        placeholders = ", ".join(["?"] * len(db_tribes))
        wheres.append(f"t.name IN ({placeholders})")
        params.extend(db_tribes)

    # 최종 SQL 조립
    final_query = f"{query} {' '.join(joins)} WHERE {' AND '.join(wheres)} ORDER BY c.cost, c.name"

    try:
        cursor.execute(final_query, params)
        rows = cursor.fetchall()
    except Exception as e:
        print(f"❌ SQL ERROR: {e}")
        rows = []
    finally:
        con.close()

    return [
        {
            "id": r[0], 
            "name": r[1], 
            "img": f"https://art.hearthstonejson.com/v1/render/latest/koKR/256x/{r[0]}.png", 
            "cost": r[3], 
            "expansion": r[4], 
            "rarity": r[5], 
            "type": r[6]
        } 
        for r in rows
    ]