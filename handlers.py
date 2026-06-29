from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.keyboards import get_main_menu, get_matches_keyboard, get_surface_keyboard
from bot.states import PredictionStates
from ml.predictor import TennisPredictor
import logging

router = Router()
predictor = TennisPredictor()

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "🎾 <b>Добро пожаловать в Tennis Predictor Bot!</b>\n\n"
        "Я помогу вам делать прогнозы на теннисные матчи на основе:\n"
        "📊 Статистики игроков\n"
        "🎯 Покрытия корта\n"
        "📈 Текущей формы\n"
        "⚡ Личных встреч\n\n"
        "Выберите действие:",
        reply_markup=get_main_menu(),
        parse_mode="HTML"
    )

@router.message(Command("help"))
async def cmd_help(message: Message):
    help_text = """
🎾 <b>Помощь по боту</b>

<b>Доступные команды:</b>
/start - Главное меню
/help - Эта справка
/predict - Быстрый прогноз

<b>Как использовать:</b>
1. Выберите "🔮 Сделать прогноз"
2. Введите имена игроков
3. Выберите покрытие
4. Получите детальный прогноз

<b>Что учитывается:</b>
• Рейтинг ATP/WTA
• Форма (последние матчи)
• Статистика на покрытии
• История личных встреч
• Усталость игроков

<i>Бот использует машинное обучение для точных прогнозов!</i>
    """
    await message.answer(help_text, parse_mode="HTML")

@router.callback_query(F.data == "make_prediction")
async def start_prediction(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "🎾 <b>Создание прогноза</b>\n\n"
        "Введите имя первого игрока:",
        parse_mode="HTML"
    )
    await state.set_state(PredictionStates.waiting_for_player1)

@router.message(PredictionStates.waiting_for_player1)
async def get_player1(message: Message, state: FSMContext):
    player1 = message.text.strip()
    await state.update_data(player1=player1)
    
    await message.answer(
        f"✅ Игрок 1: <b>{player1}</b>\n\n"
        f"Теперь введите имя второго игрока:",
        parse_mode="HTML"
    )
    await state.set_state(PredictionStates.waiting_for_player2)

@router.message(PredictionStates.waiting_for_player2)
async def get_player2(message: Message, state: FSMContext):
    player2 = message.text.strip()
    await state.update_data(player2=player2)
    
    data = await state.get_data()
    
    await message.answer(
        f"✅ Игрок 1: <b>{data['player1']}</b>\n"
        f"✅ Игрок 2: <b>{player2}</b>\n\n"
        f"Выберите покрытие:",
        reply_markup=get_surface_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(PredictionStates.waiting_for_surface)

@router.callback_query(PredictionStates.waiting_for_surface)
async def get_surface(callback: CallbackQuery, state: FSMContext):
    surface = callback.data.replace("surface_", "")
    await state.update_data(surface=surface)
    
    data = await state.get_data()
    
    await callback.message.edit_text("🔄 Анализирую данные...\nЭто может занять несколько секунд")
    
    try:
        # Получаем прогноз
        prediction = await predictor.predict(
            player1=data['player1'],
            player2=data['player2'],
            surface=surface
        )
        
        if prediction is None:
            await callback.message.edit_text(
                "❌ <b>Ошибка</b>\n\n"
                "Не удалось найти данные по одному из игроков.\n"
                "Проверьте правильность написания имен.\n\n"
                "<i>Пример: Novak Djokovic, Rafael Nadal</i>",
                reply_markup=get_main_menu(),
                parse_mode="HTML"
            )
            await state.clear()
            return
        
        surface_emoji = {
            'Hard': '🔵',
            'Clay': '🟠', 
            'Grass': '🟢',
            'Carpet': '⚪'
        }
        
        result_text = f"""
🎾 <b>{data['player1']} vs {data['player2']}</b>

{surface_emoji.get(surface, '🎯')} <b>Покрытие:</b> {surface}

━━━━━━━━━━━━━━━━━━━━
📊 <b>ПРОГНОЗ:</b>

🔵 {data['player1']}: <b>{prediction['prob_player1']:.1f}%</b>
🔴 {data['player2']}: <b>{prediction['prob_player2']:.1f}%</b>

━━━━━━━━━━━━━━━━━━━━
📈 <b>Личные встречи (H2H):</b>
Всего матчей: {prediction['h2h_total']}
Побед {data['player1']}: {prediction['h2h_player1']}
Побед {data['player2']}: {prediction['h2h_player2']}

━━━━━━━━━━━━━━━━━━━━
⚡ <b>Текущая форма:</b>
{data['player1']}: {prediction['form_player1']}
{data['player2']}: {prediction['form_player2']}

━━━━━━━━━━━━━━━━━━━━
🎯 <b>Рекомендация:</b> {prediction['recommendation']}
⭐ <b>Уверенность:</b> {prediction['confidence']}/10

<i>💡 Данные обновлены: {prediction.get('updated', 'только что')}</i>
        """
        
        await callback.message.edit_text(
            result_text,
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )
        
    except Exception as e:
        logging.error(f"Prediction error: {e}")
        await callback.message.edit_text(
            "❌ Произошла ошибка при создании прогноза.\n"
            "Попробуйте еще раз или обратитесь к администратору.",
            reply_markup=get_main_menu()
        )
    
    await state.clear()

@router.callback_query(F.data == "about")
async def show_about(callback: CallbackQuery):
    about_text = """
ℹ️ <b>О боте</b>

<b>Tennis Predictor Bot</b> - это AI-помощник для прогнозирования результатов теннисных матчей.

<b>Технологии:</b>
• Машинное обучение (Scikit-learn)
• Анализ больших данных
• Реальная статистика ATP/WTA

<b>Точность прогнозов:</b> ~73%

<b>Разработчик:</b> @your_username
<b>Версия:</b> 1.0.0

<i>Бот создан в образовательных целях</i>
    """
    await callback.message.edit_text(
        about_text,
        parse_mode="HTML",
        reply_markup=get_main_menu()
    )

@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "🎾 <b>Главное меню</b>\n\nВыберите действие:",
        reply_markup=get_main_menu(),
        parse_mode="HTML"
    )