from aiogram.fsm.state import State, StatesGroup


class NewPostState(StatesGroup):
    channel = State()
    question = State()
    option_text = State()
    option_alert = State()
    confirm = State()


NewPost = NewPostState

__all__ = ["NewPostState", "NewPost"]
