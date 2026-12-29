from aiogram.fsm.state import State, StatesGroup


class AddChannelState(StatesGroup):
    input = State()


AddChannel = AddChannelState

__all__ = ["AddChannelState", "AddChannel"]
