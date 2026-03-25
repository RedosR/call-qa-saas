from app.application.services.prompt_builder import build_analysis_prompt


class _Segment:
    def __init__(self, start, end, role, text):
        self.start_sec = start
        self.end_sec = end
        self.speaker_role = role
        self.text = text


class _Criterion:
    def __init__(self, code, name, description):
        self.code = code
        self.name = name
        self.description = description


def test_build_analysis_prompt_contains_russian_blocks():
    prompt = build_analysis_prompt(
        manager_name="Виталий Романов",
        segments=[_Segment(0, 3, "manager", "Добрый день!")],
        criteria=[_Criterion("greeting", "Приветствие", "Проверка начала разговора")],
        similar_cases=[],
    )
    assert "Менеджер: Виталий Романов" in prompt
    assert "Критерии:" in prompt
    assert "Расшифровка:" in prompt
