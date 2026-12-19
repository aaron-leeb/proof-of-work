from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Repository(Base):
    __tablename__ = "repositories"

    id: Mapped[int] = mapped_column(primary_key=True)

    github_id: Mapped[int] = mapped_column(
        BigInteger, unique=True
    )

    owner: Mapped[str] = mapped_column(String(100))

    name: Mapped[str] = mapped_column(String(100))

    url: Mapped[str]