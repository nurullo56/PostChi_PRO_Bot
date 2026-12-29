from aiogram.fsm.state import State, StatesGroup


class LinkPostState(StatesGroup):
    content = State()
    button_text = State()
    button_url = State()


LinkPost = LinkPostState

__all__ = ["LinkPostState", "LinkPost"]
