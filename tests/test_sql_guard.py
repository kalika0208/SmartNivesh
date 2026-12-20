import pytest

from app.rag.text_to_sql import clean_sql, validate_sql
from app.services.errors import AppError

GOOD = "SELECT SUM(amount) FROM expenses WHERE user_id = :user_id AND LOWER(category) LIKE '%food%'"


def test_accepts_safe_select():
    assert validate_sql(GOOD) == GOOD


def test_clean_sql_strips_markdown_and_semicolon():
    assert clean_sql("```sql\nSELECT 1;\n```") == "SELECT 1"


@pytest.mark.parametrize(
    "bad",
    [
        "DELETE FROM expenses WHERE user_id = :user_id",
        "SELECT * FROM users WHERE user_id = :user_id",                      # table not allowed
        "SELECT * FROM expenses",                                            # no user filter
        "SELECT * FROM expenses WHERE user_id = :user_id; DROP TABLE users",  # two statements
        "SELECT * FROM expenses WHERE user_id = :user_id UNION SELECT * FROM incomes",
        "SELECT * FROM expenses e JOIN incomes i ON 1=1 WHERE e.user_id = :user_id",  # joined table unfiltered
        "SELECT 1",                                                          # no table
    ],
)
def test_rejects_unsafe_sql(bad):
    with pytest.raises(AppError):
        validate_sql(bad)


def test_chunking_overlaps_and_covers_text():
    from app.rag.loader import chunk_text

    paras = [f"Paragraph number {n} " + "word " * 39 + "word" for n in range(6)]
    chunks = chunk_text("\n\n".join(paras), max_chars=500)
    assert len(chunks) > 1
    assert all(p in "\n\n".join(chunks) for p in paras)
    # last paragraph of chunk 1 is repeated at the start of chunk 2
    assert chunks[0].split("\n\n")[-1] == chunks[1].split("\n\n")[0]
