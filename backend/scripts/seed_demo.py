from datetime import datetime, timedelta
from random import choice, randint, uniform

from sqlalchemy import select

from app.infrastructure.db.session import SessionLocal
from app.infrastructure.security.auth import hash_password
from app.models.entities import (
    AnalysisCriterionScore,
    AnalysisVersion,
    CallAnalysis,
    CallRecord,
    CallTranscript,
    CriterionWeight,
    EvaluationCriterion,
    KnowledgeBaseCase,
    ManagerProfile,
    Role,
    Team,
    TranscriptSegment,
    User,
)
from app.models.enums import CallStatus, UserRole


DEFAULT_CRITERIA = [
    ("greeting", "Приветствие", "Оценка корректности начала разговора"),
    ("needs", "Выявление потребности", "Насколько качественно менеджер выяснил потребность клиента"),
    ("client_focus", "Клиентоориентированность", "Учитывал ли менеджер контекст клиента"),
    ("speech_quality", "Грамотность речи", "Чистота речи, понятность и структура"),
    ("confidence", "Уверенность и убедительность", "Уверенность менеджера и аргументация"),
    ("objections", "Работа с возражениями", "Качество отработки возражений"),
    ("upsell", "Дополнительные продажи", "Поиск возможностей для допродажи"),
    ("script", "Соблюдение скрипта", "Следование внутреннему скрипту"),
    ("empathy", "Эмпатия", "Эмоциональная поддержка и эмпатия"),
    ("next_step", "Закрытие разговора / следующий шаг", "Фиксация следующего шага"),
    ("overall_effectiveness", "Общая эффективность", "Итоговая результативность разговора"),
]


def run() -> None:
    db = SessionLocal()
    if db.execute(select(User)).scalars().first():
        print("Seed уже был выполнен.")
        return

    team = Team(name="Отдел продаж", description="Основная команда продаж и сервиса")
    db.add(team)
    db.flush()

    roles = [
        Role(code=UserRole.admin, label_ru="Администратор"),
        Role(code=UserRole.team_lead, label_ru="Руководитель"),
        Role(code=UserRole.qa_analyst, label_ru="Аналитик качества"),
    ]
    db.add_all(roles)
    db.flush()
    role_map = {r.code: r for r in roles}

    users = [
        User(email="admin@demo.ru", full_name="Ирина Администратор", hashed_password=hash_password("demo123"), role_id=role_map[UserRole.admin].id, team_id=team.id),
        User(email="lead@demo.ru", full_name="Олег Руководитель", hashed_password=hash_password("demo123"), role_id=role_map[UserRole.team_lead].id, team_id=team.id),
        User(email="qa@demo.ru", full_name="Мария Аналитик", hashed_password=hash_password("demo123"), role_id=role_map[UserRole.qa_analyst].id, team_id=team.id),
    ]
    db.add_all(users)
    db.flush()

    managers = [
        ManagerProfile(full_name="Виталий Романов", email="v.romanov@demo.ru", position="Менеджер по продажам", team_id=team.id),
        ManagerProfile(full_name="Алина Котова", email="a.kotova@demo.ru", position="Менеджер по работе с клиентами", team_id=team.id),
        ManagerProfile(full_name="Дмитрий Серов", email="d.serov@demo.ru", position="Аккаунт-менеджер", team_id=team.id),
    ]
    db.add_all(managers)
    db.flush()

    for i, (code, name, description) in enumerate(DEFAULT_CRITERIA):
        c = EvaluationCriterion(code=code, name=name, description=description, order_index=i, is_active=True)
        db.add(c)
        db.flush()
        db.add(CriterionWeight(criterion_id=c.id, team_id=team.id, weight=1.0))
    db.flush()

    criteria = db.execute(select(EvaluationCriterion)).scalars().all()
    for idx in range(12):
        manager = choice(managers)
        call = CallRecord(
            manager_id=manager.id,
            uploaded_by_id=users[1].id,
            filename=f"call_{idx + 1}.wav",
            storage_path=f"/app/storage/demo_call_{idx + 1}.wav",
            mime_type="audio/wav",
            duration_sec=randint(120, 720),
            status=CallStatus.completed,
            status_message_ru="Завершён",
            call_datetime=datetime.utcnow() - timedelta(days=idx * 3),
            overall_score=round(uniform(5.2, 8.9), 2),
            needs_manual_review=idx % 4 == 0,
        )
        db.add(call)
        db.flush()

        transcript = CallTranscript(call_id=call.id, full_text="Клиент интересуется сроками внедрения и стоимостью.")
        db.add(transcript)
        db.flush()
        db.add_all(
            [
                TranscriptSegment(transcript_id=transcript.id, start_sec=0.0, end_sec=4.0, speaker_role="manager", text="Добрый день, удобно говорить?"),
                TranscriptSegment(transcript_id=transcript.id, start_sec=4.1, end_sec=8.0, speaker_role="client", text="Да, давайте обсудим условия."),
                TranscriptSegment(transcript_id=transcript.id, start_sec=8.1, end_sec=20.0, speaker_role="manager", text="Какие задачи хотите закрыть в первую очередь?"),
            ]
        )

        version = AnalysisVersion(
            call_id=call.id,
            version_number=1,
            source="auto",
            response_json={"demo": True, "text": "Демонстрационный анализ"},
            provenance={"seed": True},
        )
        db.add(version)
        db.flush()

        analysis = CallAnalysis(
            call_id=call.id,
            analysis_version_id=version.id,
            manager_name=manager.full_name,
            overall_score=float(call.overall_score),
            sales_readiness_score=round(uniform(5.0, 9.0), 2),
            client_interest_level=round(uniform(4.0, 9.5), 2),
            churn_risk=round(uniform(0.1, 0.7), 2),
            close_probability=round(uniform(0.2, 0.9), 2),
            summary="Демонстрационный анализ: разговор в целом продуктивный, но есть точки роста.",
            strengths=["Уверенное начало разговора", "Хорошая структура"],
            weaknesses=["Недостаточно конкретный следующий шаг"],
            missed_opportunities=["Не уточнили бюджет и сроки принятия решения"],
            bad_phrases=["В целом обычно так работает"],
            replacement_phrases=["Давайте уточним ваши сроки и зафиксируем конкретный план внедрения."],
            key_questions_to_ask=["Какой бюджет вы рассматриваете на первый этап?"],
            needs_manual_review=call.needs_manual_review,
            llm_trace={"provider": "seed-mock"},
        )
        db.add(analysis)
        db.flush()

        for c in criteria:
            score = randint(5, 9)
            db.add(
                AnalysisCriterionScore(
                    analysis_id=analysis.id,
                    criterion_id=c.id,
                    score=score,
                    short_reason=f"Критерий '{c.name}' оценён как {score}/10.",
                    evidence_snippets=["Добрый день, удобно говорить?"],
                    strengths=["Формулировка понятна"] if score >= 7 else [],
                    weaknesses=["Нужна более уверенная аргументация"] if score < 7 else [],
                    recommendation="Использовать вопросную технику для уточнения контекста.",
                    suggested_better_phrase="Правильно ли понимаю, что для вас важнее скорость внедрения и SLA поддержки?",
                    confidence=round(uniform(0.62, 0.95), 2),
                    needs_manual_review=score < 6,
                )
            )

    kb = [
        KnowledgeBaseCase(
            title="Слабая отработка возражения по цене",
            situation="Клиент считает стоимость высокой и сравнивает с конкурентом.",
            bad_example="Цена фиксированная, ничего не поделаем.",
            good_example="Понимаю, цена важна. Давайте сопоставим стоимость с экономией по вашим KPI.",
            recommendation="Подкрепляйте цену бизнес-эффектом и кейсом похожего клиента.",
            tags=["возражения", "цена"],
            embedding=[0.11] * 32,
            is_active=True,
        ),
        KnowledgeBaseCase(
            title="Нет чёткого следующего шага",
            situation="После презентации менеджер завершил разговор без договорённости о следующем контакте.",
            bad_example="Ну, тогда подумайте и вернитесь.",
            good_example="Предлагаю в четверг в 14:00 короткий созвон на 20 минут и согласуем план запуска.",
            recommendation="Всегда фиксируйте дату и формат следующего шага.",
            tags=["закрытие", "следующий_шаг"],
            embedding=[0.22] * 32,
            is_active=True,
        ),
    ]
    db.add_all(kb)
    db.commit()
    print("Demo seed успешно выполнен.")


if __name__ == "__main__":
    run()
