from aiogram.fsm.state import State, StatesGroup


class ChannelConsultState(StatesGroup):
    interest = State()


ChannelConsult = ChannelConsultState

__all__ = ["ChannelConsultState", "ChannelConsult"]
