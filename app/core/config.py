import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True, slots=True)
class Settings:
    bot_token: str
    api_id: int
    api_hash: str
    secret: str
    web_url: str
    price: int
    support: str
    gemini_api_key: str = ""
    db_path: str = "Postchi.db"
    free_posts: int = 2
    plan_days: int = 30
    interval: int = 3600
    post_limit: int = 100

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        secret = os.environ["SECRET_KEY"]
        if len(secret) < 16 or secret.startswith("uzun-"):
            raise SystemExit(".env da SECRET_KEY ni o'zgartiring (16+ belgi)")
        return cls(
            bot_token=os.environ["BOT_TOKEN"],
            api_id=int(os.getenv("API_ID") or 0),
            api_hash=os.getenv("API_HASH", ""),
            secret=secret,
            web_url=os.getenv("WEB_URL", "http://127.0.0.1:8000").rstrip("/"),
            price=int(os.getenv("PRICE_STARS", "150")),
            support=os.getenv("SUPPORT", ""),
            gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        )
