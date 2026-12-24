from app.services.rules_engine import check_spam


def test_ordinary_comment_with_single_url_not_spam() -> None:
    result = check_spam("Here is the official docs link: https://fastapi.tiangolo.com")
    assert result["is_spam"] is False
    assert result["action"] == "allow"


def test_repeated_promotional_links_flagged() -> None:
    result = check_spam("Visit https://spam.example.com and https://spam.example.com now!")
    assert result["is_spam"] is True
    assert result["action"] == "review"


def test_scam_phrase_flagged() -> None:
    result = check_spam("Message me for free crypto and guaranteed profit!")
    assert result["is_spam"] is True
    assert result["action"] == "review"


def test_excessive_repeated_characters_flagged() -> None:
    result = check_spam("Hellooooooooooooooo check my bio")
    assert result["is_spam"] is True
    assert result["action"] == "review"
