"""Answer rules given to the model."""

from app.ai_gateway.answers.prompts import system_prompt


def test_comparisons_state_prices_and_profit_not_only_differences():
    prompt = system_prompt("Japanese")
    assert "never answer with differences only" in prompt
    assert "MUST contain" in prompt and "the local-currency amount and its yen amount" in prompt
    assert "the summary must agree with all lines" in prompt
    assert "Profit (利益 / 利润) means the buyback price minus the Apple retail price" in prompt
    assert "one short line per capacity" in prompt


def test_language_is_passed_through():
    assert "Respond in Chinese." in system_prompt("Chinese")
