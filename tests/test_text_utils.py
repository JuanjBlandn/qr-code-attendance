from utils.text_utils import normalize_name


def test_normalize_name_removes_accents_and_case() -> None:
    assert normalize_name("  JuÁn José  ") == "juan jose"


def test_normalize_name_empty_input() -> None:
    assert normalize_name("") == ""
