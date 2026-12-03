from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.community import Community


class Contributor(Base):
    __tablename__ = "contributors"

    id: Mapped[int] = mapped_column(primary_key=True)

    github_id: Mapped[int] = mapped_column(BigInteger, unique=True)

    github_username: Mapped[str] = mapped_column(String(100))

    avatar_url: Mapped[str | None]

    is_active: Mapped[bool] = mapped_column(default=True)

    communities: Mapped[list["Community"]] = relationship(secondary="community_memberships", back_populates="contributors")