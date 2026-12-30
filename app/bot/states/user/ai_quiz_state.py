from aiogram.fsm.state import State, StatesGroup


class AIQuizState(StatesGroup):
    channel = State()
    topic = State()
    confirm = State()


# Qisqa nom alias
AIQuiz = AIQuizState

__all__ = ["AIQuizState", "AIQuiz"]
