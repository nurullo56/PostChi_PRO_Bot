from aiogram.fsm.state import State, StatesGroup


class BroadcastState(StatesGroup):
    message = State()


Broadcast = BroadcastState

__all__ = ["BroadcastState", "Broadcast"]
