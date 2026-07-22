"""In-memory fakes for domain repository ports — used by unit tests and by
API integration tests via dependency override, so the suite runs without a
live Postgres instance."""

from uuid import UUID

from app.domain.entities.article import Article
from app.domain.entities.user import User
from app.domain.entities.verification_report import VerificationReport
from app.domain.repositories.article_repository import ArticleRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.repositories.verification_report_repository import VerificationReportRepository


class FakeUserRepository(UserRepository):
    def __init__(self) -> None:
        self._users: dict[UUID, User] = {}

    async def get_by_id(self, user_id: UUID) -> User | None:
        return self._users.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        return next((u for u in self._users.values() if u.email == email.lower()), None)

    async def create(self, user: User) -> User:
        self._users[user.id] = user
        return user

    async def update(self, user: User) -> User:
        self._users[user.id] = user
        return user

    async def list_all(self, *, offset: int = 0, limit: int = 50) -> list[User]:
        items = sorted(self._users.values(), key=lambda u: u.created_at, reverse=True)
        return items[offset : offset + limit]

    async def delete(self, user_id: UUID) -> None:
        self._users.pop(user_id, None)


class FakeArticleRepository(ArticleRepository):
    def __init__(self) -> None:
        self._articles: dict[UUID, Article] = {}

    async def create(self, article: Article) -> Article:
        self._articles[article.id] = article
        return article

    async def get_by_id(self, article_id: UUID) -> Article | None:
        return self._articles.get(article_id)

    async def update(self, article: Article) -> Article:
        self._articles[article.id] = article
        return article

    async def list_by_submitter(
        self, submitter_id: UUID, *, offset: int = 0, limit: int = 50
    ) -> list[Article]:
        items = sorted(
            (a for a in self._articles.values() if a.submitted_by_id == submitter_id),
            key=lambda a: a.created_at,
            reverse=True,
        )
        return items[offset : offset + limit]


class FakeVerificationReportRepository(VerificationReportRepository):
    def __init__(self) -> None:
        self._reports: dict[UUID, VerificationReport] = {}

    async def create(self, report: VerificationReport) -> VerificationReport:
        self._reports[report.article_id] = report
        return report

    async def get_by_article_id(self, article_id: UUID) -> VerificationReport | None:
        return self._reports.get(article_id)
