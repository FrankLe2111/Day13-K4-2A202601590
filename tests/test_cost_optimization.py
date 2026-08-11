from app.incidents import STATE
from app.mock_llm import FakeLLM


def test_cost_spike_is_capped_by_output_token_budget(monkeypatch) -> None:
    monkeypatch.setenv("MAX_OUTPUT_TOKENS", "180")
    monkeypatch.setattr("app.mock_llm.random.randint", lambda _low, _high: 180)
    STATE["cost_spike"] = True
    try:
        response = FakeLLM().generate("short prompt")
    finally:
        STATE["cost_spike"] = False

    assert response.usage.output_tokens == 180
