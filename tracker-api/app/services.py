
from datetime import UTC, datetime
from threading import Lock

from app.models import Category, RecordStatus, TrackerRecord
from app.schemas import RecordCreate, RecordUpdate

records: dict[int, TrackerRecord] = {}
next_id = 1
records_lock = Lock()


class RecordNotFoundError(Exception):
    pass


class IllegalTransitionError(Exception):
    pass


ALLOWED_TRANSITIONS: dict[RecordStatus, set[RecordStatus]] = {
    "new": {"in_review"},
    "in_review": {"approved", "rejected"},
    "approved": {"fulfilled"},
    "fulfilled": set(),
    "rejected": set(),
}


def current_time() -> datetime:
    return datetime.now(UTC)


def create_record(data: RecordCreate) -> TrackerRecord:
    global next_id

    with records_lock:
        now = current_time()

        record = TrackerRecord(
            id=next_id,
            title=data.title,
            description=data.description,
            owner=data.owner,
            category=data.category,
            status="new",
            created_at=now,
            updated_at=now,
        )

        records[next_id] = record
        next_id += 1

        return record


def get_all_records(
    status: RecordStatus | None = None,
    category: Category | None = None,
    q: str | None = None,
    sort: str = "-id",
    limit: int = 20,
    offset: int = 0,
) -> dict[str, object]:

    with records_lock:
        result = list(records.values())

        if status is not None:
            result = [
                record for record in result
                if record.status == status
            ]

        if category is not None:
            result = [
                record for record in result
                if record.category == category
            ]

        if q is not None:
            search = q.casefold()
            result = [
                record for record in result
                if search in record.title.casefold()
                or search in record.description.casefold()
            ]

        sort_fields = {
            "id": lambda record: record.id,
            "created_at": lambda record: record.created_at,
            "title": lambda record: record.title.casefold(),
        }

        descending = sort.startswith("-")
        sort_field = sort[1:] if descending else sort

        result.sort(
            key=sort_fields[sort_field],
            reverse=descending,
        )

        total = len(result)
        items = result[offset:offset + limit]

        return {
            "items": items,
            "total": total,
            "limit": limit,
            "offset": offset,
        }


def get_record(record_id: int) -> TrackerRecord:
    with records_lock:
        record = records.get(record_id)

        if record is None:
            raise RecordNotFoundError

        return record


def update_record(
    record_id: int,
    data: RecordUpdate,
) -> TrackerRecord:

    with records_lock:
        record = records.get(record_id)

        if record is None:
            raise RecordNotFoundError

        if data.title is not None:
            record.title = data.title

        if data.description is not None:
            record.description = data.description

        if data.owner is not None:
            record.owner = data.owner

        if data.category is not None:
            record.category = data.category

        record.updated_at = current_time()

        return record


def transition_record(
    record_id: int,
    target_status: RecordStatus,
) -> TrackerRecord:

    with records_lock:
        record = records.get(record_id)

        if record is None:
            raise RecordNotFoundError

        allowed = ALLOWED_TRANSITIONS[record.status]

        if target_status not in allowed:
            raise IllegalTransitionError

        record.status = target_status
        record.updated_at = current_time()

        return record
