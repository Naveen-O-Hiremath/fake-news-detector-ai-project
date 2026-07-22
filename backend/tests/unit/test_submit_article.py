import pytest

from app.application.dto.article_dto import SubmitArticleInput
from app.application.use_cases.articles.submit_article import SubmitArticleUseCase
from app.domain.enums import ArticleStatus, SourceType
from tests.fakes import FakeArticleRepository


@pytest.mark.asyncio
async def test_submit_text_article_starts_pending() -> None:
    repo = FakeArticleRepository()
    use_case = SubmitArticleUseCase(repo)
    submitter_id = __import__("uuid").uuid4()

    result = await use_case.execute(
        SubmitArticleInput(
            submitted_by_id=submitter_id,
            source_type=SourceType.TEXT,
            raw_text="The moon is made of cheese.",
        )
    )

    assert result.status == ArticleStatus.PENDING
    assert result.source_type == SourceType.TEXT
    assert result.source_url is None
    stored = await repo.get_by_id(result.id)
    assert stored is not None
    assert stored.raw_text == "The moon is made of cheese."


@pytest.mark.asyncio
async def test_submit_url_article_keeps_source_url() -> None:
    repo = FakeArticleRepository()
    use_case = SubmitArticleUseCase(repo)

    result = await use_case.execute(
        SubmitArticleInput(
            submitted_by_id=__import__("uuid").uuid4(),
            source_type=SourceType.URL,
            raw_text="extracted page text",
            source_url="https://example.com/article",
        )
    )

    assert result.source_type == SourceType.URL
    assert result.source_url == "https://example.com/article"
