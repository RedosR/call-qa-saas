from app.application.providers.mock_providers import MockLLMAnalysisProvider


def test_mock_llm_provider_returns_valid_result():
    result = MockLLMAnalysisProvider().analyze("тест")
    assert result.manager_name
    assert 0 <= result.close_probability <= 1
    assert len(result.criteria_scores) > 0
    assert all(item.criterion_name for item in result.criteria_scores)
