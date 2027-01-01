import pytest

from storage.investigation_store import (
    save_investigation,
    get_investigation,
    list_investigations,
    record_decision
)

from workflows.investigation_state import (
    create_investigation_state
)


def sample_state():

    state = create_investigation_state(
        "INC001",
        "Investigate missing payments."
    )

    state["status"] = "reported"

    state["approval_required"] = True

    state["report"] = "Investigation completed."

    return state


def test_save_investigation(tmp_path):

    db_path = tmp_path / "test.db"

    run_id = save_investigation(
        sample_state(),
        db_path
    )

    result = get_investigation(
        run_id,
        db_path
    )

    assert result["incident_id"] == "INC001"

    assert result["approval_status"] == "pending"

    assert result["state"]["report"] == "Investigation completed."


def test_investigation_history(tmp_path):

    db_path = tmp_path / "test.db"

    save_investigation(sample_state(), db_path)
    save_investigation(sample_state(), db_path)

    assert len(list_investigations(db_path)) == 2


def test_human_approval(tmp_path):

    db_path = tmp_path / "test.db"

    run_id = save_investigation(
        sample_state(),
        db_path
    )

    result = record_decision(
        run_id,
        "approved",
        "Sirine",
        db_path=db_path
    )

    assert result["approval_status"] == "approved"

    assert result["reviewer"] == "Sirine"

    assert result["decided_at"] is not None


def test_human_rejection(tmp_path):

    db_path = tmp_path / "test.db"

    run_id = save_investigation(
        sample_state(),
        db_path
    )

    result = record_decision(
        run_id,
        "rejected",
        "Sirine",
        "Additional evidence required",
        db_path
    )

    assert result["approval_status"] == "rejected"


def test_prevent_duplicate_decision(tmp_path):

    db_path = tmp_path / "test.db"

    run_id = save_investigation(
        sample_state(),
        db_path
    )

    record_decision(
        run_id,
        "approved",
        "Sirine",
        db_path=db_path
    )

    with pytest.raises(ValueError):

        record_decision(
            run_id,
            "rejected",
            "Sirine",
            db_path=db_path
        )
