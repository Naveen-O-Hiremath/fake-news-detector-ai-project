"""Repository port for `Article` — implemented in the infrastructure layer."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.article import Article


class ArticleRepository(ABC):
    @abstractmethod
    async def create(self, article: Article) -> Article: ...

    @abstractmethod
    async def get_by_id(self, article_id: UUID) -> Article | None: ...

    @abstractmethod
    async def update(self, article: Article) -> Article: ...

    @abstractmethod
    async def list_by_submitter(
        self, submitter_id: UUID, *, offset: int = 0, limit: int = 50
    ) -> list[Article]: ...
