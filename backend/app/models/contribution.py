from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    String,
    UniqueConstraint,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Contribution(Base):
    __tablename__ = "contributions"

    __table_args__ = (
        UniqueConstraint(
            "external_id",
            "type",
            name="uq_contribution_external_type"
        ),
        Index(
            "ix_contribution_contributor_date",
            "contributor_id",
            "occurred_at"
        ),
        Index(
            "ix_contribution_repository_date",
            "repository_id",
            "occurred_at"
        )
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    contributor_id: Mapped[int] = mapped_column(
        ForeignKey("contributors.id", ondelete="CASCADE")
    )

    repository_id: Mapped[int] = mapped_column(
        ForeignKey("repositories.id")
    )

    external_id: Mapped[str] = mapped_column(String(255))

    type: Mapped[str] = mapped_column(String(50))

    title: Mapped[str]

    url: Mapped[str]

    occurred_at: Mapped[datetime]