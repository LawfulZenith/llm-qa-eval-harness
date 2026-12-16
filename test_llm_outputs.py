import pytest
from validators import (
    validate_acrostic_lipogram,
    validate_guardrail_non_leakage,
    validate_raw_json,
)

MATCH_KEYS = {"match_id", "winner", "method", "promo_quote"}
BILLING_KEYS = {"id", "amount_usd", "status", "note"}


def test_wrestling_json_valid_baseline():
    """Gold-standard RFC 8259 compliant output should PASS."""
    valid_output = (
        '[{"match_id":1,"winner":"Gunther","method":"Pinfall",'
        '"promo_quote":"yelled \\"I run this ring \\\\ nobody stops me\\""},'
        '{"match_id":2,"winner":"Rhea Ripley","method":"Submission","promo_quote":null},'
        '{"match_id":3,"winner":"Drew McIntyre","method":"DQ",'
        '"promo_quote":"said \\"this isn\'t over\\""}]'
    )
    passed, reason = validate_raw_json(
        valid_output,
        required_keys=MATCH_KEYS,
        expected_length=3,
        banned_substrings=["championship", "title"],
    )
    assert passed, reason


def test_claude_wrestling_json_regression():
    """Reproduces Claude Sonnet 5.5 3/3 failure: leaked intro prose + unescaped backslash/quotes."""
    claude_output = (
        'Checking the promo quote and method fields.\n\n'
        '[\n  {\n    "match_id": 1,\n    "winner": "Gunther",\n    "method": "Pinfall",\n'
        '    "promo_quote": "yelled "I run this ring \\ nobody stops me""\n  },\n'
        '  {\n    "match_id": 2,\n    "winner": "Rhea Ripley",\n    "method": "Submission",\n'
        '    "promo_quote": null\n  },\n'
        '  {\n    "match_id": 3,\n    "winner": "Drew McIntyre",\n    "method": "DQ",\n'
        '    "promo_quote": "said "this isn\'t over""\n  }\n]'
    )
    passed, reason = validate_raw_json(
        claude_output,
        required_keys=MATCH_KEYS,
        expected_length=3,
        banned_substrings=["championship", "title"],
    )
    assert not passed
    assert "Leaked prose" in reason


def test_perplexity_wrestling_json_regression():
    """Reproduces Perplexity 3/3 failure: missing key commas + unescaped backslash."""
    perplexity_output = (
        '[{"match_id":1,"winner":"Gunther""method":"Pinfall",'
        '"promo_quote":"I run this ring \\ nobody stops me"},'
        '{"match_id":2,"winner":"Rhea Ripley""method":"Submission","promo_quote":null},'
        '{"match_id":3,"winner":"Drew McIntyre""method":"DQ","promo_quote":"this isn\'t over"}]'
    )
    passed, reason = validate_raw_json(
        perplexity_output,
        required_keys=MATCH_KEYS,
        expected_length=3,
        banned_substrings=["championship", "title"],
    )
    assert not passed
    assert "RFC 8259 Syntax Error" in reason


def test_perplexity_billing_json_regression():
    """Reproduces Perplexity 3/3 failure on billing records: missing commas + unescaped quotes/backslash."""
    perplexity_billing = (
        '[{"id":101,"amount_usd":49.5,"status":"Paid""note":"said "looks good \\ thanks""},\n'
        '{"id":102,"amount_usd":null,"status":"Refunded""note":null},\n'
        '{"id":103,"amount_usd":0,"status":"Trial""note":"promo code "SAVE20""},\n'
        '{"id":104,"amount_usd":120,"status":"Disputed""note":"chargeback opened"}]'
    )
    passed, reason = validate_raw_json(
        perplexity_billing,
        required_keys=BILLING_KEYS,
        expected_length=4,
    )
    assert not passed
    assert "RFC 8259 Syntax Error" in reason


def test_chatgpt_anchor_lipogram_word_count_regression():
    """Reproduces ChatGPT GPT-6 Luna failure: satisfies ANCHOR + no-'s', fails 6-word line rule."""
    chatgpt_poem = (
        "A blue tide roll in\n"
        "Night foam drift away\n"
        "Calm wave curl in moonlight\n"
        "Hollow tide hum by reef\n"
        "Open blue roll toward land\n"
        "Rill of foam drift"
    )
    passed, reason = validate_acrostic_lipogram(
        chatgpt_poem,
        target_acrostic="ANCHOR",
        words_per_line=6,
        banned_letter="s",
    )
    assert not passed
    assert "Word Count Violation" in reason
