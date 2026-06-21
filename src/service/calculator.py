class ProbabilityCalculator:
    def __init__(self):
        # 카드 정보, 당시 조건 풀 수, 스텝 확률을 저장할 리스트
        self.basket = []

    def clear(self):
        """리스트를 비웁니다."""
        self.basket.clear()

    def add_card(self, card, pool_size, count):
        """선택된 카드와 당시의 조건 풀 크기를 기반으로 단계별 확률을 기록합니다."""
        actual_pool = pool_size if pool_size > 0 else 1
        step_prob = count / actual_pool
        
        card_data = {
            "name": card.get("name", "알 수 없는 카드"),
            "pool_size": actual_pool,
            "step_prob": step_prob,
            "gen_count": count
        }
        self.basket.append(card_data)
        return card_data

    def calculate_final_probability(self) -> float:
        """리스트에 담긴 모든 독립 시행 확률을 누적 곱셈 연산합니다."""
        if not self.basket:
            return 0.0
            
        final_prob = 1.0
        for item in self.basket:
            final_prob *= item["step_prob"]
        return final_prob

    def get_basket(self):
        """현재까지 쌓인 리스트를 반환합니다."""
        return self.basket