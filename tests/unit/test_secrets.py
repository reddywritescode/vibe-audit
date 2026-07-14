from vibe_audit.checks.secrets_js import entropy, mask_secret


def test_mask_secret_never_returns_full_value() -> None:
    assert mask_secret("sk_live_1234567890abcdef") == "sk_l...cdef"


def test_entropy_scores_random_looking_tokens() -> None:
    assert entropy("0123456789abcdefABCDEF_-zzzzzzzz") > 3.5
