"""Concrete `ArticleRepository` backed by SQLAlchemy 2 async sessions."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.article import Article
from app.domain.repositories.article_repository import ArticleRepository
from app.infrastructure.database.models.article_model import ArticleModel


def _to_entity(model: ArticleModel) -> Article:
    return Article(
        id=model.id,
        submitted_by_id=model.submitted_by_id,
        source_type=model.source_type,
        source_url=model.source_url,
        raw_text=model.raw_text,
        language=model.language,
        status=model.status,
        error_message=model.error_message,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class SqlAlchemyArticleRepository(ArticleRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, article: Article) -> Article:
        model = ArticleModel(
            id=article.id,
            submitted_by_id=article.submitted_by_id,
            source_type=article.source_type,
            source_url=article.source_url,
            raw_text=article.raw_text,
            language=article.language,
            status=article.status,
            error_message=article.error_message,
        )
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return _to_entity(model)

    async def get_by_id(self, article_id: UUID) -> Article | None:
        model = await self._session.get(ArticleModel, article_id)
        return _to_entity(model) if model else None

    async def update(self, article: Article) -> Article:
        model = await self._session.get(ArticleModel, article.id)
        if model is None:
            raise ValueError(f"Article {article.id} not found")
        model.language = article.language
        model.status = article.status
        model.error_message = article.error_message
        await self._session.flush()
        await self._session.refresh(model)
        return _to_entity(model)

    async def list_by_submitter(
        self, submitter_id: UUID, *, offset: int = 0, limit: int = 50
    ) -> list[Article]:
        result = await self._session.execute(
            select(ArticleModel)
            .where(ArticleModel.submitted_by_id == submitter_id)
            .offset(offset)
            .limit(limit)
            .order_by(ArticleModel.created_at.desc())
        )
        return [_to_entity(m) for m in result.scalars().all()]
