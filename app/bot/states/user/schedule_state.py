from aiogram.fsm.state import State, StatesGroup


class ScheduleState(StatesGroup):
    channel = State()
    content = State()
    when = State()
    kind = State()


__all__ = ["ScheduleState"]
