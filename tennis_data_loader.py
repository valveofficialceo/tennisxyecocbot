import pandas as pd
import requests
from datetime import datetime
import os

class TennisDataLoader:
    """Загрузка данных из GitHub репозитория Jeff Sackmann"""
    
    BASE_URL = "https://raw.githubusercontent.com/JeffSackmann/tennis_atp/master"
    
    def __init__(self, cache_dir='data/cache'):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
    
    async def load_atp_matches(self, year=2024):
        """Загрузка матчей ATP за год"""
        url = f"{self.BASE_URL}/atp_matches_{year}.csv"
        cache_file = f"{self.cache_dir}/atp_{year}.csv"
        
        # Проверка кэша
        if os.path.exists(cache_file):
            return pd.read_csv(cache_file)
        
        # Загрузка из интернета
        try:
            df = pd.read_csv(url)
            df.to_csv(cache_file, index=False)
            return df
        except Exception as e:
            print(f"Ошибка загрузки данных: {e}")
            return None
    
    async def load_rankings(self, date=None):
        """Загрузка рейтинга ATP"""
        if date is None:
            date = datetime.now().strftime("%Y%m%d")
        
        url = f"{self.BASE_URL}/atp_rankings_{date[:6]}.csv"
        
        try:
            df = pd.read_csv(url)
            return df
        except:
            # Если не найден текущий, берем последний известный
            url = f"{self.BASE_URL}/atp_rankings_current.csv"
            return pd.read_csv(url)
    
    async def get_player_stats(self, player_name, years=[2023, 2024]):
        """Получение статистики игрока"""
        all_matches = []
        
        for year in years:
            df = await self.load_atp_matches(year)
            if df is None:
                continue
            
            # Фильтрация матчей игрока
            player_matches = df[
                (df['winner_name'].str.contains(player_name, case=False, na=False)) |
                (df['loser_name'].str.contains(player_name, case=False, na=False))
            ]
            all_matches.append(player_matches)
        
        if not all_matches:
            return None
        
        matches = pd.concat(all_matches, ignore_index=True)
        
        # Расчет статистики
        total_matches = len(matches)
        wins = len(matches[matches['winner_name'].str.contains(player_name, case=False, na=False)])
        
        # Статистика по покрытиям
        hard_matches = matches[matches['surface'] == 'Hard']
        clay_matches = matches[matches['surface'] == 'Clay']
        grass_matches = matches[matches['surface'] == 'Grass']
        
        hard_wr = self._calc_win_rate(hard_matches, player_name)
        clay_wr = self._calc_win_rate(clay_matches, player_name)
        grass_wr = self._calc_win_rate(grass_matches, player_name)
        
        # Последние 10 матчей для формы
        recent = matches.sort_values('tourney_date', ascending=False).head(10)
        recent_results = []
        
        for _, match in recent.iterrows():
            is_winner = player_name.lower() in match['winner_name'].lower()
            recent_results.append({
                'result': 'W' if is_winner else 'L',
                'date': match['tourney_date'],
                'opponent': match['loser_name'] if is_winner else match['winner_name'],
                'surface': match['surface']
            })
        
        return {
            'name': player_name,
            'matches_played': total_matches,
            'wins': wins,
            'losses': total_matches - wins,
            'win_rate': (wins / total_matches * 100) if total_matches > 0 else 0,
            'hard_wr': hard_wr,
            'clay_wr': clay_wr,
            'grass_wr': grass_wr,
            'recent_matches': recent_results,
            'ranking': await self._get_player_rank(player_name)
        }
    
    def _calc_win_rate(self, matches, player_name):
        """Расчет процента побед на покрытии"""
        if len(matches) == 0:
            return 50.0
        
        wins = len(matches[matches['winner_name'].str.contains(player_name, case=False, na=False)])
        return (wins / len(matches) * 100)
    
    async def _get_player_rank(self, player_name):
        """Получение рейтинга игрока"""
        try:
            rankings = await self.load_rankings()
            # Поиск игрока в рейтинге (упрощенно)
            # В реальности нужно использовать player_id
            return 50  # Заглушка
        except:
            return 100
    
    async def get_h2h(self, player1, player2, years=[2020, 2021, 2022, 2023, 2024]):
        """История личных встреч"""
        all_matches = []
        
        for year in years:
            df = await self.load_atp_matches(year)
            if df is None:
                continue
            
            # Матчи между двумя игроками
            h2h_matches = df[
                ((df['winner_name'].str.contains(player1, case=False, na=False)) & 
                 (df['loser_name'].str.contains(player2, case=False, na=False))) |
                ((df['winner_name'].str.contains(player2, case=False, na=False)) & 
                 (df['loser_name'].str.contains(player1, case=False, na=False)))
            ]
            all_matches.append(h2h_matches)
        
        if not all_matches:
            return {'total': 0, 'player1_wins': 0, 'player2_wins': 0}
        
        matches = pd.concat(all_matches, ignore_index=True)
        
        player1_wins = len(matches[matches['winner_name'].str.contains(player1, case=False, na=False)])
        player2_wins = len(matches) - player1_wins
        
        return {
            'total': len(matches),
            'player1_wins': player1_wins,
            'player2_wins': player2_wins,
            'matches': matches.to_dict('records')
        }