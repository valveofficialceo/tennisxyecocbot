from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu():
    keyboard = [
        [InlineKeyboardButton(text="🔮 Сделать прогноз", callback_data="make_prediction")],
        [InlineKeyboardButton(text="ℹ️ О боте", callback_data="about")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_surface_keyboard():
    keyboard = [
        [InlineKeyboardButton(text="🔵 Хард (Hard)", callback_data="surface_Hard")],
        [InlineKeyboardButton(text="🟠 Грунт (Clay)", callback_data="surface_Clay")],
        [InlineKeyboardButton(text="🟢 Трава (Grass)", callback_data="surface_Grass")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_matches_keyboard(matches):
    keyboard = []
    for match in matches[:10]:  # Показываем максимум 10 матчей
        button_text = f"{match['player1']} vs {match['player2']}"
        keyboard.append([
            InlineKeyboardButton(
                text=button_text,
                callback_data=f"match_{match['id']}"
            )
        ])
    keyboard.append([InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)