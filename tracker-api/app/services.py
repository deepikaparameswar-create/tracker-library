
from datetime import UTC, datetime
from typing import cast

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models import (
    Category,
    RecordStatus,
    StatusEvent,
    TrackerRecord,
)
from app.schemas import RecordCreate, RecordUpdate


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


def create_record(
    db: Session,
    data: RecordCreate,
    owner: str,
) -> TrackerRecord:
    record = TrackerRecord(
        title=data.title,
        description=data.description,
        owner=owner,
        category=data.category,
        status="new",
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


def get_all_records(
    db: Session,
    status: RecordStatus | None = None,
    category: Category | None = None,
    q: str | None = None,
    sort: str = "-id",
    limit: int = 20,
    offset: int = 0,
    owner_filter: str | None = None,
) -> dict[str, object]:
    statement = select(TrackerRecord)

    if owner_filter is not None:
        statement = statement.where(
            TrackerRecord.owner == owner_filter
        )

    if status is not None:
        statement = statement.where(
            TrackerRecord.status == status
        )

    if category is not None:
        statement = statement.where(
            TrackerRecord.category == category
        )

    if q:
        search = f"%{q}%"
        statement = statement.where(
            or_(
                TrackerRecord.title.ilike(search),
                TrackerRecord.description.ilike(search),
            )
        )

    total_statement = select(func.count()).select_from(
        statement.subquery()
    )
    total = db.scalar(total_statement) or 0

    sort_fields = {
        "id": TrackerRecord.id,
        "created_at": TrackerRecord.created_at,
        "title": TrackerRecord.title,
    }

    descending = sort.startswith("-")
    sort_field = sort[1:] if descending else sort
    column = sort_fields[sort_field]

    if descending:
        statement = statement.order_by(column.desc())
    else:
        statement = statement.order_by(column.asc())

    statement = statement.offset(offset).limit(limit)

    items = list(db.scalars(statement).all())

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


def get_record(
    db: Session,
    record_id: int,
    owner_filter: str | None = None,
) -> TrackerRecord:
    statement = select(TrackerRecord).where(
        TrackerRecord.id == record_id
    )

    if owner_filter is not None:
        statement = statement.where(
            TrackerRecord.owner == owner_filter
        )

    record = db.scalar(statement)

    if record is None:
        raise RecordNotFoundError

    return record


def update_record(
    db: Session,
    record_id: int,
    data: RecordUpdate,
) -> TrackerRecord:
    record = get_record(db, record_id)

    if data.title is not None:
        record.title = data.title

    if data.description is not None:
        record.description = data.description

    if data.category is not None:
        record.category = data.category

    record.updated_at = current_time()

    db.commit()
    db.refresh(record)

    return record


def transition_record(
    db: Session,
    record_id: int,
    target_status: RecordStatus,
    owner_filter: str | None = None,
) -> TrackerRecord:
    statement = (
        select(TrackerRecord)
        .where(TrackerRecord.id == record_id)
        .with_for_update()
    )

    if owner_filter is not None:
        statement = statement.where(
            TrackerRecord.owner == owner_filter
        )

    record = db.scalar(statement)

    if record is None:
        raise RecordNotFoundError

    current_status = cast(RecordStatus, record.status)
    allowed = ALLOWED_TRANSITIONS[current_status]

    if target_status not in allowed:
        raise IllegalTransitionError

    event = StatusEvent(
        record_id=record.id,
        old_status=record.status,
        new_status=target_status,
    )

    record.status = target_status
    record.updated_at = current_time()

    db.add(event)
    db.commit()
    db.refresh(record)

    return record
