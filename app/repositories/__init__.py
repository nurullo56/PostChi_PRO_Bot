from app.repositories.channels_repo import ChannelRepository
from app.repositories.links_repo import LinkRepository
from app.repositories.posts_repo import PostRepository
from app.repositories.referrals_repo import ReferralRepository
from app.repositories.schedule_repo import ScheduleRepository
from app.repositories.statistics_repo import StatisticsRepository, StatsRepository
from app.repositories.users_repo import ADMINS, UserRepository

__all__ = [
    "UserRepository",
    "ChannelRepository",
    "PostRepository",
    "ReferralRepository",
    "LinkRepository",
    "ScheduleRepository",
    "StatisticsRepository",
    "StatsRepository",
    "ADMINS",
]
