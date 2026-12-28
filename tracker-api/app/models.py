
from datetime import datetime
from typing import Literal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

Category = Literal["hardware", "software", "access", "other"]

RecordStatus = Literal[
    "new",
    "in_review",
    "approved",
    "fulfilled",
    "rejected",
]


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('requester', 'reviewer', 'admin')",
            name="users_role_allowed",
        ),
        Index(
            "idx_users_username_lower",
            func.lower(text("username")),
            unique=True,
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
        autoincrement=True,
    )
    username: Mapped[str] = mapped_column(String(80), nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'requester'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )


class TrackerRecord(Base):
    __tablename__ = "records"

    __table_args__ = (
        CheckConstraint(
            "char_length(btrim(title)) BETWEEN 3 AND 120",
            name="records_title_length",
        ),
        CheckConstraint(
            "char_length(description) <= 2000",
            name="records_description_length",
        ),
        CheckConstraint(
            "char_length(btrim(owner)) BETWEEN 1 AND 80",
            name="records_owner_length",
        ),
        CheckConstraint(
            "category IN ('hardware', 'software', 'access', 'other')",
            name="records_category_allowed",
        ),
        CheckConstraint(
            "status IN ('new', 'in_review', 'approved', 'fulfilled', 'rejected')",
            name="records_status_allowed",
        ),
        Index(
            "idx_records_status_category_created_at",
            "status",
            "category",
            text("created_at DESC"),
        ),
        Index(
            "idx_records_title_lower",
            text("lower(title)"),
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
        autoincrement=True,
    )
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        server_default=text("''"),
    )
    owner: Mapped[str] = mapped_column(String(80), nullable=False)
    category: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'new'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    status_events: Mapped[list["StatusEvent"]] = relationship(
        back_populates="record",
        cascade="all, delete-orphan",
    )


class StatusEvent(Base):
    __tablename__ = "status_events"

    __table_args__ = (
        CheckConstraint(
            "old_status IN ('new', 'in_review', 'approved', 'fulfilled', 'rejected')",
            name="status_events_old_status_allowed",
        ),
        CheckConstraint(
            "new_status IN ('new', 'in_review', 'approved', 'fulfilled', 'rejected')",
            name="status_events_new_status_allowed",
        ),
        Index(
            "idx_status_events_record_changed_at",
            "record_id",
            text("changed_at DESC"),
            text("id DESC"),
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
        autoincrement=True,
    )
    record_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("records.id", ondelete="CASCADE"),
        nullable=False,
    )
    old_status: Mapped[str] = mapped_column(String(20), nullable=False)
    new_status: Mapped[str] = mapped_column(String(20), nullable=False)
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    record: Mapped[TrackerRecord] = relationship(
        back_populates="status_events",
    )
