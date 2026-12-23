
from datetime import datetime
from typing import Literal

Category = Literal["hardware", "software", "access", "other"]

RecordStatus = Literal[
    "new",
    "in_review",
    "approved",
    "fulfilled",
    "rejected",
]


class TrackerRecord:
    def __init__(
        self,
        id: int,
        title: str,
        description: str,
        owner: str,
        category: Category,
        status: RecordStatus,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        self.id = id
        self.title = title
        self.description = description
        self.owner = owner
        self.category = category
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at
