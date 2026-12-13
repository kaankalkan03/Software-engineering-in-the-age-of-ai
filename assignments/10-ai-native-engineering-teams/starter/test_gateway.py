import pytest
from unittest.mock import patch
import gateway_app
import benchmark
import json
import os

def test_routing_model_selection():
    assert gateway_app.EASY_MODEL == "gemini/gemini-3.5-flash-lite"
    assert gateway_app.HARD_MODEL == "gemini/gemini-3.8-flash"
    assert gateway_app.FALLBACK_MODEL == "gemini/gemini-3.5-flash-lite"

@patch("gateway_app.litellm.completion")
@patch("gateway_app.litellm.completion_cost")
def test_call_model_success(mock_cost, mock_completion):
    mock_response = {
        "choices": [{"message": {"content": "positive"}}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}
    }
    mock_completion.return_value = mock_response
    mock_cost.return_value = 0.0001

    content, metrics = gateway_app.call_model("gemini/gemini-3.5-flash-lite", "test prompt")
    
    assert content == "positive"
    assert metrics["model"] == "gemini/gemini-3.5-flash-lite"
    assert metrics["fallback_status"] is False
    assert metrics["token_usage"]["total_tokens"] == 15
    assert metrics["estimated_cost"] == 0.0001
    assert "latency" in metrics

class MockUsageModel:
    def model_dump(self):
        return {"prompt_tokens": 15, "completion_tokens": 10, "total_tokens": 25}

@patch("gateway_app.litellm.completion")
@patch("gateway_app.litellm.completion_cost")
def test_call_model_usage_model_dump(mock_cost, mock_completion):
    mock_response = {
        "choices": [{"message": {"content": "test output"}}],
        "usage": MockUsageModel()
    }
    mock_completion.return_value = mock_response
    mock_cost.return_value = 0.0005

    content, metrics = gateway_app.call_model("gemini/gemini-3.5-flash-lite", "prompt")
    assert content == "test output"
    assert isinstance(metrics["token_usage"], dict)
    assert metrics["token_usage"]["total_tokens"] == 25

@patch("gateway_app.litellm.completion")
@patch("gateway_app.litellm.completion_cost")
def test_call_model_fallback(mock_cost, mock_completion):
    mock_success_response = {
        "choices": [{"message": {"content": "Fallback explanation"}}],
        "usage": {"prompt_tokens": 20, "completion_tokens": 10, "total_tokens": 30}
    }
    mock_completion.side_effect = [Exception("API Timeout"), mock_success_response]
    mock_cost.return_value = 0.0002

    content, metrics = gateway_app.call_model("gemini/gemini-3.8-flash", "bug prompt")

    assert content == "Fallback explanation"
    assert metrics["model"] == gateway_app.FALLBACK_MODEL
    assert metrics["fallback_status"] is True
    assert metrics["token_usage"]["total_tokens"] == 30

@patch("gateway_app.litellm.completion")
def test_call_model_fallback_infinite_loop_prevention(mock_completion):
    mock_completion.side_effect = Exception("Primary & Fallback down")

    with pytest.raises(Exception, match="Primary & Fallback down"):
        gateway_app.call_model(gateway_app.FALLBACK_MODEL, "prompt")

def test_benchmark_partial_recovery_and_atomic_save(tmp_path):
    original_results_file = benchmark.RESULTS_FILE
    test_results_file = tmp_path / "benchmark_results.json"
    benchmark.RESULTS_FILE = str(test_results_file)
    try:
        # Write valid data first
        valid_data = {"sentiment_runs": [{"id": 1, "status": "success", "output": "positive"}], "bug_runs": []}
        benchmark.save_results(valid_data)
        assert test_results_file.exists()

        # Write corrupted/partially written data
        test_results_file.write_text('{"sentiment_runs": [{"id": 1, "status": "success"}, {"id": 2, "status": "error"', encoding="utf-8")

        loaded = benchmark.load_existing_results()
        # Should recover valid runs successfully
        assert "sentiment_runs" in loaded
        assert len(loaded["sentiment_runs"]) == 1
        assert loaded["sentiment_runs"][0]["id"] == 1
        assert loaded["sentiment_runs"][0]["status"] == "success"
    finally:
        benchmark.RESULTS_FILE = original_results_file

