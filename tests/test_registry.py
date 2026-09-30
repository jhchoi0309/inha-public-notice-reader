from app.config import SOURCE_BY_ID


def test_all_required_sources_are_represented() -> None:
    assert set(SOURCE_BY_ID) == {
        "inha-academic",
        "inha-calendar",
        "inha-ee",
        "job-inha",
        "inha-ipp",
        "inha-scholarship",
        "inha-student",
        "inha-sw",
        "inha-startup",
        "inha-international",
        "inha-rise",
        "inha-linc",
        "inha-aix",
        "inha-fvt",
        "inha-semiconductor",
        "inha-ctlt",
        "inha-library",
    }


def test_iclass_is_not_configured() -> None:
    assert all("class" not in source_id.casefold() for source_id in SOURCE_BY_ID)
