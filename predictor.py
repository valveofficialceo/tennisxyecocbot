from data.collectors.tennis_data_loader import TennisDataLoader
import logging

class TennisPredictor:
    def __init__(self):
        self.data_loader = TennisDataLoader()
        self.model_loaded = True
        logging.info("Tennis predictor initialized with real data source")
    
    async def predict(self, player1: str, player2: str, surface: str):
        """Прогноз с использованием реальных данных"""
        try:
            # Загружаем реальную статистику
            p1_stats = await self.data_loader.get_player_stats(player1)
            p2_stats = await self.data_loader.get_player_stats(player2)
            h2h = await self.data_loader.get_h2h(player1, player2)
            
            if p1_stats is None or p2_stats is None:
                return None
            
            # Расчет вероятностей на основе реальных данных
            
            # 1. Базовые вероятности от формы
            p1_form_score = p1_stats['win_rate'] / 100
            p2_form_score = p2_stats['win_rate'] / 100
            
            # 2. Корректировка по покрытию
            surface_key = f"{surface.lower()}_wr"
            p1_surface = p1_stats.get(surface_key, 50) / 100
            p2_surface = p2_stats.get(surface_key, 50) / 100
            
            # 3. Учет H2H
            h2h_factor = 0.5  # нейтральный
            if h2h['total'] > 0:
                h2h_factor = h2h['player1_wins'] / h2h['total']
            
            # 4. Комбинированная вероятность (веса можно настроить)
            prob_player1 = (
                0.4 * p1_form_score +      # 40% - общая форма
                0.35 * p1_surface +         # 35% - форма на покрытии
                0.25 * h2h_factor           # 25% - личные встречи
            )
            
            prob_player1 = max(0.1, min(0.9, prob_player1))  # Ограничение 10-90%
            prob_player2 = 1 - prob_player1
            
            # Форматирование последних результатов
            form_p1 = ''.join(['✅' if m['result'] == 'W' else '❌' 
                              for m in p1_stats['recent_matches'][:5]])
            form_p2 = ''.join(['✅' if m['result'] == 'W' else '❌' 
                              for m in p2_stats['recent_matches'][:5]])
            
            # Уверенность в прогнозе
            confidence = min(10, int(abs(prob_player1 - prob_player2) * 20))
            
            # Рекомендация
            favorite = player1 if prob_player1 > prob_player2 else player2
            max_prob = max(prob_player1, prob_player2)
            
            if max_prob > 0.70:
                recommendation = f"🟢 Сильная ставка на {favorite}"
            elif max_prob > 0.60:
                recommendation = f"🟡 Умеренная ставка на {favorite}"
            else:
                recommendation = "🟠 Матч непредсказуем, ставка рискованна"
            
            return {
                'prob_player1': prob_player1 * 100,
                'prob_player2': prob_player2 * 100,
                'h2h_total': h2h['total'],
                'h2h_player1': h2h['player1_wins'],
                'h2h_player2': h2h['player2_wins'],
                'form_player1': form_p1,
                'form_player2': form_p2,
                'confidence': confidence,
                'recommendation': recommendation,
                'updated': 'данные 2024',
                # Дополнительная информация
                'p1_total_matches': p1_stats['matches_played'],
                'p2_total_matches': p2_stats['matches_played'],
                'p1_win_rate': p1_stats['win_rate'],
                'p2_win_rate': p2_stats['win_rate']
            }
            
        except Exception as e:
            logging.error(f"Prediction error: {e}")
            return None