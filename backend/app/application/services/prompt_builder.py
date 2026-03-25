from app.models.entities import EvaluationCriterion, KnowledgeBaseCase, TranscriptSegment


DEFAULT_PROMPT_TEMPLATE_RU = """
Ты аналитик качества звонков отдела продаж и клиентского сервиса.
Проанализируй разговор и верни строго JSON согласно схеме.
Оцени менеджера по критериям от 1 до 10.
Все объяснения и рекомендации пиши только на русском языке.
Обязательно укажи слабые места, упущенные возможности, плохие фразы и улучшенные формулировки.
"""


def build_analysis_prompt(
    manager_name: str,
    segments: list[TranscriptSegment],
    criteria: list[EvaluationCriterion],
    similar_cases: list[KnowledgeBaseCase],
    template_ru: str | None = None,
) -> str:
    transcript_block = "\n".join(
        [f"[{round(s.start_sec, 1)}-{round(s.end_sec, 1)}] {s.speaker_role}: {s.text}" for s in segments]
    )
    criteria_block = "\n".join([f"- {c.code}: {c.name}. {c.description}" for c in criteria])
    cases_block = "\n".join([f"- {c.title}: {c.recommendation}" for c in similar_cases]) or "Нет похожих кейсов."
    prompt = template_ru or DEFAULT_PROMPT_TEMPLATE_RU
    return (
        f"{prompt}\n"
        f"Менеджер: {manager_name}\n\n"
        f"Критерии:\n{criteria_block}\n\n"
        f"Похожие подтверждённые кейсы:\n{cases_block}\n\n"
        f"Расшифровка:\n{transcript_block}\n"
    )
