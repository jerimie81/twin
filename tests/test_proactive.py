from twin.proactive.engine import ProactiveAssistanceEngine
from twin.proactive.metrics import calculate_proactive_metrics
from twin.proactive.types import TaskStatus


def test_proactive_multi_step_and_undo():
    engine = ProactiveAssistanceEngine()

    task = engine.propose_task(
        goal="Reschedule team sync to tomorrow",
        steps=["stage_calendar_reschedule", "create_draft_reminder"],
        confidence=0.95,
    )
    assert task.status == TaskStatus.PROPOSED

    # Execute step 1
    undo1 = engine.execute_step(task.task_id, "stage_calendar_reschedule", {"event_id": "e-1", "new_time": "15:00"})
    assert task.status == TaskStatus.IN_PROGRESS
    assert len(task.completed_steps) == 1

    # Execute step 2
    undo2 = engine.execute_step(task.task_id, "create_draft_reminder", {"recipient": "team", "text": "New time 3pm"})
    assert task.status == TaskStatus.COMPLETED

    # Execute Undo
    undone = engine.undo_task(task.task_id)
    assert len(undone) == 2
    assert task.status == TaskStatus.UNDONE


def test_proactive_ambiguity_and_clarification():
    engine = ProactiveAssistanceEngine()

    task = engine.propose_task(
        goal="Send files to Bob",
        steps=["propose_email_draft"],
        ambiguity_score=0.75,  # High ambiguity
        clarification_question="Which files would you like to attach for Bob?",
    )
    assert task.status == TaskStatus.CLARIFYING
    assert task.clarification_question is not None

    # User answers clarification
    updated = engine.answer_clarification(task.task_id, "Send the Q3 roadmap PDF.")
    assert updated.status == TaskStatus.PROPOSED
    assert updated.clarification_response == "Send the Q3 roadmap PDF."


def test_proactive_abstention_on_low_confidence():
    engine = ProactiveAssistanceEngine()

    task = engine.propose_task(
        goal="Speculative action without strong evidence",
        steps=["stage_note_update"],
        confidence=0.35,  # Low confidence -> abstain
    )
    assert task.status == TaskStatus.ABSTAINED
    assert "Abstained" in task.stop_reason


def test_proactive_metrics_calculation():
    engine = ProactiveAssistanceEngine()

    t1 = engine.propose_task("Task 1", steps=["create_draft_reminder"], confidence=0.95)
    engine.execute_step(t1.task_id, "create_draft_reminder", {})

    t2 = engine.propose_task("Task 2", steps=["stage_note_update"], ambiguity_score=0.8)

    t3 = engine.propose_task("Task 3", steps=[], confidence=0.2)  # Abstained

    t4 = engine.propose_task("Task 4", steps=["stage_calendar_reschedule"], confidence=0.9)
    engine.execute_step(t4.task_id, "stage_calendar_reschedule", {})
    engine.undo_task(t4.task_id)  # Undone / overridden

    report = calculate_proactive_metrics([t1, t2, t3, t4])
    assert report.total_tasks == 4
    assert report.completed_count == 1
    assert report.clarified_count == 1
    assert report.abstained_count == 1
    assert report.undone_count == 1
    assert report.success_rate == 0.25
    assert report.clarification_rate == 0.25
    assert report.abstention_rate == 0.25
    assert report.override_rate == 0.25
