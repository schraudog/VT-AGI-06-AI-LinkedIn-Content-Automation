
# --------------------------------------------------
# Shared validation utilities
# --------------------------------------------------

class ContentValidationError(ValueError):
    """Raised when AI-generated content fails validation."""


def validate_ideas(ideas: list[str]) -> None:
    """
    Ensure exactly three distinct, non-empty ideas.
    """

    if len(ideas) != 3:
        raise ContentValidationError(
            "Expected exactly three content ideas."
        )

    cleaned = [idea.strip() for idea in ideas]

    if any(not idea for idea in cleaned):
        raise ContentValidationError(
            "Content ideas cannot be empty."
        )

    if len(set(idea.casefold() for idea in cleaned)) != 3:
        raise ContentValidationError(
            "Content ideas must be unique."
        )


def validate_draft(draft: str) -> None:
    """
    Ensure the LinkedIn draft meets our word limit.
    """

    word_count = len(draft.split())

    if not 75 <= word_count <= 125:
        raise ContentValidationError(
            f"Draft has {word_count} words; "
            "expected between 75 and 125."
        )


def validate_hashtags(hashtags: list[str]) -> None:
    """
    Verify hashtag count, format and uniqueness.
    """

    if not 3 <= len(hashtags) <= 5:
        raise ContentValidationError(
            "Expected between three and five hashtags."
        )

    if any(
        not tag.startswith("#") or len(tag) < 2
        for tag in hashtags
    ):
        raise ContentValidationError(
            "Every hashtag must begin with # and contain text."
        )

    normalized = [tag.casefold() for tag in hashtags]

    if len(set(normalized)) != len(normalized):
        raise ContentValidationError(
            "Duplicate hashtags detected."
        )
