from datetime import date, datetime, timezone

import pytest

from scripts import training_data as seed


def test_fixture_has_stable_ids_and_full_coverage():
    reference = date(2026, 12, 16)
    today = datetime(2026, 12, 16, tzinfo=timezone.utc)
    tasks = seed.build_tasks(reference)
    assert tasks == seed.build_tasks(reference)
    assert len(tasks) == len({task["_id"] for task in tasks}) == 36
    assert {task["status"] for task in tasks} == set(seed.STATUSES)
    assert {task["priority"] for task in tasks} == set(seed.PRIORITIES)
    for status in seed.STATUSES:
        group = [task for task in tasks if task["status"] == status]
        assert any("due_date" not in task for task in group)
        assert any(task["due_date"] < today for task in group if "due_date" in task)
        assert any(task["due_date"] == today for task in group if "due_date" in task)
        assert any(task["due_date"] > today for task in group if "due_date" in task)
    assert all(task["completed"] == (task["status"] == "completed") for task in tasks)
    assert any(len(task["tags"]) > 1 for task in tasks)
    assert any(not task["tags"] for task in tasks)
    assert all("is_overdue" not in task for task in tasks)
    assert [t["_id"] for t in tasks] == [t["_id"] for t in seed.build_tasks(date(2026, 12, 17))]


@pytest.mark.parametrize(
    ("environment", "args"),
    [
        ("production", ["reset", "--db-name", "farm_training", "--confirm-reset"]),
        (None, ["seed", "--db-name", "farm_training"]),
        ("test", ["reset", "--db-name", "farm_intro", "--confirm-reset"]),
        ("test", ["reset", "--db-name", "farm_training"]),
        ("test", ["seed", "--db-name", "farm_training", "--mongo-port", "0"]),
    ],
)
def test_protections_run_before_connecting(monkeypatch, environment, args):
    if environment is None:
        monkeypatch.delenv("APP_ENV", raising=False)
    else:
        monkeypatch.setenv("APP_ENV", environment)

    def should_not_connect(*args, **kwargs):
        pytest.fail("unsafe invocation reached MongoDB")

    monkeypatch.setattr(seed, "MongoClient", should_not_connect)
    with pytest.raises(SystemExit) as error:
        seed.main(args)
    assert error.value.code == 2
