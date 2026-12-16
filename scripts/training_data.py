"""Seed and restore a disposable, local FARM training database."""

import argparse
import os
import re
from datetime import date, datetime, time, timedelta, timezone
from uuid import NAMESPACE_URL, uuid5

from pymongo import MongoClient, UpdateOne
from pymongo.errors import PyMongoError

STATUSES = ("pending", "in_progress", "completed")
PRIORITIES = ("low", "medium", "high")
TAG_SETS = (("work", "review"), ("home",), ("work", "practice"), ("learning",), ())


def build_tasks(reference_date):
    """Return 36 fictional MongoDB records with stable IDs and a predictable mix."""
    tasks = []
    for index in range(36):
        status = STATUSES[index % 3]
        priority = PRIORITIES[(index // 3) % 3]
        offset = (-7, 0, 7, None)[index // 9]
        task = {
            "_id": str(uuid5(NAMESPACE_URL, f"farm-task-lab/training/{index + 1}")),
            "name": f"Training task {index + 1:02d}",
            "description": f"Fictional {status} task with {priority} priority.",
            "status": status,
            "completed": status == "completed",
            "priority": priority,
            "tags": list(TAG_SETS[index % len(TAG_SETS)]),
            "created_at": datetime.combine(reference_date, time.min, timezone.utc)
            - timedelta(minutes=36 - index),
        }
        if offset is not None:
            task["due_date"] = datetime.combine(
                reference_date + timedelta(days=offset), time.min, timezone.utc
            )
        tasks.append(task)
    return tasks


def apply_tasks(collection, tasks, *, reset=False):
    if reset:
        collection.delete_many({})
    operations = [
        UpdateOne(
            {"_id": task["_id"]},
            {"$setOnInsert": {key: value for key, value in task.items() if key != "_id"}},
            upsert=True,
        )
        for task in tasks
    ]
    return collection.bulk_write(operations, ordered=False).upserted_count


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seed", "reset"))
    parser.add_argument("--db-name", required=True, help="Use farm_training or farm_training_<name>.")
    parser.add_argument("--reference-date", type=date.fromisoformat, metavar="YYYY-MM-DD")
    parser.add_argument("--mongo-port", type=int, default=27017)
    parser.add_argument("--confirm-reset", action="store_true", help="Allow deleting tasks from the named training database.")
    args = parser.parse_args(argv)

    if os.getenv("APP_ENV") not in {"development", "test"}:
        parser.error("set APP_ENV to development or test")
    if not re.fullmatch(r"farm_training(?:_[a-z0-9_]{1,40})?", args.db_name):
        parser.error("only farm_training or farm_training_<name> is allowed")
    if not 1 <= args.mongo_port <= 65535:
        parser.error("invalid MongoDB port")
    if args.action == "reset" and not args.confirm_reset:
        parser.error("reset deletes all tasks in this training database; pass --confirm-reset")
    try:
        tasks = build_tasks(args.reference_date or datetime.now(timezone.utc).date())
    except OverflowError:
        parser.error("reference date is too close to the supported date range boundary")

    try:
        with MongoClient(
            f"mongodb://127.0.0.1:{args.mongo_port}/",
            directConnection=True,
            serverSelectionTimeoutMS=3000,
        ) as client:
            client.admin.command("ping")
            inserted = apply_tasks(client[args.db_name]["tasks"], tasks, reset=args.action == "reset")
    except PyMongoError:
        parser.exit(1, "Training data operation failed; check the local MongoDB and rerun.\n")

    print(f"{args.db_name}: {inserted} inserted from {len(tasks)} training fixtures.")


if __name__ == "__main__":
    main()
