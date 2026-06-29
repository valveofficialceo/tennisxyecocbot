from aiogram.fsm.state import State, StatesGroup

class PredictionStates(StatesGroup):
    waiting_for_player1 = State()
    waiting_for_player2 = State()
    waiting_for_surface = State()