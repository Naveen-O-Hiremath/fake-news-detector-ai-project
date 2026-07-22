"""Use case: submit content (text/URL/OCR'd attachment) for fact-checking.

Only creates the `Article` row (status=pending) — triggering the async
verification job is an infrastructure concern handled by the API layer
after this use case returns, so the use case stays testable without Celery.
"""

from app.application.dto.article_dto import ArticleOutput, SubmitArticleInput
from app.domain.entities.article import Article
from app.domain.repositories.article_repository import ArticleRepository


class SubmitArticleUseCase:
    def __init__(self, article_repository: ArticleRepository) -> None:
        self._articles = article_repository

    async def execute(self, data: SubmitArticleInput) -> ArticleOutput:
        article = Article(
            submitted_by_id=data.submitted_by_id,
            source_type=data.source_type,
            raw_text=data.raw_text,
            source_url=data.source_url,
        )
        created = await self._articles.create(article)

        return ArticleOutput(
            id=created.id,
            submitted_by_id=created.submitted_by_id,
            source_type=created.source_type,
            source_url=created.source_url,
            language=created.language,
            status=created.status,
            error_message=created.error_message,
            created_at=created.created_at,
        )
