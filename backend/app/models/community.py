from datetime import date

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Community(Base):
    __tablename__ = "communities"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(150), unique=True)

    start_date: Mapped[date | None]
    end_date: Mapped[date | None]

    contributors: Mapped[list["Contributor"]] = relationship(secondary="community_memberships", back_populates="communities")