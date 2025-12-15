import json
import os
import logging
from datetime import datetime
from typing import Optional, Dict, List
from database.models import User, GameStats, Transaction

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.users_file = 'database/users.json'
        self.games_file = 'database/games.json'
        self.transactions_file = 'database/transactions.json'
        self.rooms_file = 'database/rooms.json'
        self.stats_file = 'database/stats.json'  # Файл для статистики с датой начала сбора
        self._ensure_dirs()
        self._init_stats()
        
    def _ensure_dirs(self):
        os.makedirs('database', exist_ok=True)
        for file in [self.users_file, self.games_file, self.transactions_file, self.rooms_file, self.stats_file]:
            if not os.path.exists(file):
                with open(file, 'w') as f:
                    json.dump({}, f)
    
    def _init_stats(self):
        """Инициализация статистики - устанавливает дату начала сбора данных, если её нет"""
        stats_data = self._load_json(self.stats_file)
        if 'stats_start_date' not in stats_data:
            stats_data['stats_start_date'] = datetime.now().isoformat()
            self._save_json(self.stats_file, stats_data)
            logger.info("Статистика инициализирована - начинаем сбор данных с нуля")
    
    def get_stats_start_date(self) -> datetime:
        """Получить дату начала сбора статистики"""
        stats_data = self._load_json(self.stats_file)
        if 'stats_start_date' in stats_data:
            try:
                return datetime.fromisoformat(stats_data['stats_start_date'])
            except:
                pass
        # Если дата не установлена, устанавливаем текущую
        start_date = datetime.now()
        stats_data['stats_start_date'] = start_date.isoformat()
        self._save_json(self.stats_file, stats_data)
        return start_date
    
    def _load_json(self, file: str) -> dict:
        try:
            with open(file, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_json(self, file: str, data: dict):
        with open(file, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    # Users
    def _cleanup_bonus_entries(self, user: User):
        """Удаляет истекшие бонусные записи и обновляет bonus_balance"""
        current_time = datetime.now()
        valid_entries = []
        total_bonus = 0.0
        
        if not user.bonus_entries:
            user.bonus_balance = 0.0
            return
        
        for entry in user.bonus_entries:
            try:
                expires_at_value = entry.get('expires_at')
                
                # Если expires_at отсутствует или None, считаем бонус неистекающим
                if expires_at_value is None:
                    valid_entries.append(entry)
                    total_bonus += entry.get('amount', 0.0)
                    continue
                
                # Если это уже datetime объект
                if isinstance(expires_at_value, datetime):
                    expires_at = expires_at_value
                # Если это строка
                elif isinstance(expires_at_value, str):
                    expires_at = datetime.fromisoformat(expires_at_value)
                else:
                    # Неизвестный тип - пропускаем запись
                    continue
                
                # Проверяем, не истек ли бонус
                if expires_at > current_time:
                    valid_entries.append(entry)
                    total_bonus += entry.get('amount', 0.0)
            except (ValueError, TypeError, KeyError) as e:
                # Если ошибка при обработке записи, пропускаем её
                logger.warning(f"Ошибка обработки бонусной записи: {e}, entry: {entry}")
                continue
        
        user.bonus_entries = valid_entries
        user.bonus_balance = total_bonus
    
    def get_user(self, user_id: int) -> Optional[User]:
        data = self._load_json(self.users_file)
        if str(user_id) not in data:
            return None
        
        user_data = data[str(user_id)]
        user = User(
            user_id=user_data['user_id'],
            username=user_data.get('username', ''),
            balance=user_data.get('balance', 0.0),
            bonus_balance=user_data.get('bonus_balance', 0.0),
            bonus_entries=user_data.get('bonus_entries', [])
        )
        user.registration_date = datetime.fromisoformat(user_data['registration_date'])
        user.referrer_id = user_data.get('referrer_id')
        user.is_first_deposit = user_data.get('is_first_deposit', True)
        
        # Очищаем истекшие бонусы
        self._cleanup_bonus_entries(user)
        
        return user
    
    def find_user_by_username(self, username: str) -> Optional[User]:
        """Находит пользователя по username (без @). Если несколько пользователей с одинаковым username, возвращает самого свежего."""
        if not username:
            return None
        
        # Убираем @ если есть
        username = username.lstrip('@').lower()
        
        data = self._load_json(self.users_file)
        matching_users = []
        
        for user_id_str, user_data in data.items():
            user_username = user_data.get('username', '').lower()
            if user_username == username:
                user_id = int(user_id_str)
                registration_date_str = user_data.get('registration_date', '')
                try:
                    if registration_date_str:
                        registration_date = datetime.fromisoformat(registration_date_str) if isinstance(registration_date_str, str) else registration_date_str
                    else:
                        registration_date = datetime.min
                except:
                    registration_date = datetime.min
                
                matching_users.append((user_id, registration_date))
        
        if not matching_users:
            return None
        
        # Если несколько пользователей, выбираем самого свежего (с самой поздней датой регистрации)
        if len(matching_users) > 1:
            logger.warning(f"Найдено {len(matching_users)} пользователей с username '{username}'. Выбираю самого свежего.")
            # Сортируем по дате регистрации (самый свежий первым)
            matching_users.sort(key=lambda x: x[1], reverse=True)
        
        user_id = matching_users[0][0]
        return self.get_user(user_id)
    
    def find_all_users_by_username(self, username: str) -> List[User]:
        """Находит всех пользователей с указанным username"""
        if not username:
            return []
        
        # Убираем @ если есть
        username = username.lstrip('@').lower()
        
        data = self._load_json(self.users_file)
        matching_users = []
        
        for user_id_str, user_data in data.items():
            user_username = user_data.get('username', '').lower()
            if user_username == username:
                user_id = int(user_id_str)
                user = self.get_user(user_id)
                if user:
                    matching_users.append(user)
        
        return matching_users
    
    def create_user(self, user: User):
        data = self._load_json(self.users_file)
        data[str(user.user_id)] = {
            'user_id': user.user_id,
            'username': user.username,
            'balance': user.balance,
            'bonus_balance': getattr(user, 'bonus_balance', 0.0),
            'bonus_entries': getattr(user, 'bonus_entries', []),
            'registration_date': user.registration_date.isoformat(),
            'referrer_id': user.referrer_id,
            'is_first_deposit': user.is_first_deposit
        }
        self._save_json(self.users_file, data)
    
    def update_user(self, user: User):
        self.create_user(user)
    
    def update_username(self, user_id: int, new_username: str) -> bool:
        """Обновляет username пользователя если он изменился. Возвращает True если обновил."""
        data = self._load_json(self.users_file)
        if str(user_id) not in data:
            return False
        
        old_username = data[str(user_id)].get('username', '')
        if old_username != new_username:
            data[str(user_id)]['username'] = new_username
            self._save_json(self.users_file, data)
            logger.info(f"Username обновлен для {user_id}: '{old_username}' -> '{new_username}'")
            return True
        return False
    
    def update_balance(self, user_id: int, new_balance: float):
        user = self.get_user(user_id)
        if user:
            user.balance = new_balance
            self.update_user(user)
    
    # Game Stats
    def get_game_stats(self, user_id: int, game_type: str) -> GameStats:
        data = self._load_json(self.games_file)
        key = f"{user_id}_{game_type}"
        
        if key not in data:
            stats = GameStats(user_id, game_type)
            self._save_game_stats(stats)
            return stats
        
        stats_data = data[key]
        stats = GameStats(user_id, game_type)
        stats.games_played = stats_data.get('games_played', 0)
        stats.games_won = stats_data.get('games_won', 0)
        stats.games_lost = stats_data.get('games_lost', 0)
        stats.total_winnings = stats_data.get('total_winnings', 0.0)
        stats.total_losses = stats_data.get('total_losses', 0.0)
        return stats
    
    def _save_game_stats(self, stats: GameStats):
        data = self._load_json(self.games_file)
        key = f"{stats.user_id}_{stats.game_type}"
        data[key] = {
            'user_id': stats.user_id,
            'game_type': stats.game_type,
            'games_played': stats.games_played,
            'games_won': stats.games_won,
            'games_lost': stats.games_lost,
            'total_winnings': stats.total_winnings,
            'total_losses': stats.total_losses
        }
        self._save_json(self.games_file, data)
    
    def update_game_stats(self, stats: GameStats):
        self._save_game_stats(stats)
        # Также сохраняем в файл отслеживания для статистики
        self._track_game_stats(stats)
    
    def _track_game_stats(self, stats: GameStats):
        """Отслеживание статистики игр с датами для админской статистики"""
        games_stats_file = 'database/games_stats_tracking.json'
        games_stats_tracking = self._load_json(games_stats_file)
        
        if 'start_date' not in games_stats_tracking:
            stats_start_date = self.get_stats_start_date()
            games_stats_tracking['start_date'] = stats_start_date.isoformat()
        
        game_key = f"{stats.user_id}_{stats.game_type}"
        current_date = datetime.now().isoformat()
        
        if game_key not in games_stats_tracking.get('games', {}):
            games_stats_tracking.setdefault('games', {})[game_key] = {
                'date': current_date,
                'winnings': 0.0,
                'losses': 0.0,
                'played': 0,
                'won': 0,
                'lost': 0
            }
        
        game_tracking = games_stats_tracking['games'][game_key]
        game_tracking['winnings'] = float(stats.total_winnings)
        game_tracking['losses'] = float(stats.total_losses)
        game_tracking['played'] = int(stats.games_played)
        game_tracking['won'] = int(stats.games_won)
        game_tracking['lost'] = int(stats.games_lost)
        game_tracking['date'] = current_date  # Обновляем дату последней игры
        
        self._save_json(games_stats_file, games_stats_tracking)
    
    # Transactions
    def add_transaction(self, transaction: Transaction):
        data = self._load_json(self.transactions_file)
        transaction_id = len(data) + 1
        data[str(transaction_id)] = {
            'user_id': transaction.user_id,
            'amount': transaction.amount,
            'transaction_type': transaction.transaction_type,
            'date': transaction.date.isoformat(),
            'status': transaction.status,
            'source': getattr(transaction, 'source', None)  # Источник транзакции
        }
        self._save_json(self.transactions_file, data)
    
    def get_user_transactions(self, user_id: int) -> List[Dict]:
        data = self._load_json(self.transactions_file)
        return [
            trans for trans in data.values()
            if trans['user_id'] == user_id
        ]
    
    # Rooms
    def get_rooms(self, game_type: str) -> List[Dict]:
        data = self._load_json(self.rooms_file)
        rooms = data.get(game_type, [])
        # Удаляем старые комнаты
        current_time = datetime.now()
        active_rooms = [
            room for room in rooms
            if (current_time - datetime.fromisoformat(room['created_at'])).seconds < 300  # 5 минут
        ]
        if len(active_rooms) != len(rooms):
            data[game_type] = active_rooms
            self._save_json(self.rooms_file, data)
        return active_rooms
    
    def create_room(self, game_type: str, owner_id: int, bet: float) -> Dict:
        data = self._load_json(self.rooms_file)
        if game_type not in data:
            data[game_type] = []
        
        room = {
            'id': len(data[game_type]) + 1,
            'owner_id': owner_id,
            'bet': bet,
            'players': [owner_id],
            'max_players': 2,
            'created_at': datetime.now().isoformat(),
            'status': 'waiting'
        }
        data[game_type].append(room)
        self._save_json(self.rooms_file, data)
        return room

db = Database()

