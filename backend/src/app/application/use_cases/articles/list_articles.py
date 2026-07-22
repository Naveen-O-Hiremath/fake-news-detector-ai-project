"""Use case: list the articles a given user has submitted, most recent
first."""

from uuid import UUID

from app.application.dto.article_dto import ArticleOutput
from app.domain.repositories.article_repository import ArticleRepository


class ListArticlesUseCase:
    def __init__(self, article_repository: ArticleRepository) -> None:
        self._articles = article_repository

    async def execute(
        self, submitter_id: UUID, *, offset: int = 0, limit: int = 50
    ) -> list[ArticleOutput]:
        articles = await self._articles.list_by_submitter(submitter_id, offset=offset, limit=limit)
        return [
            ArticleOutput(
                id=a.id,
                submitted_by_id=a.submitted_by_id,
                source_type=a.source_type,
                source_url=a.source_url,
                language=a.language,
                status=a.status,
                error_message=a.error_message,
                created_at=a.created_at,
            )
            for a in articles
        ]
