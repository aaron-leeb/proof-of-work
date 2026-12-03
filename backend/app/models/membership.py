from sqlalchemy import Table, Column, ForeignKey

from app.database import Base


community_memberships = Table(
    "community_memberships",
    Base.metadata,

    Column("contributor_id",ForeignKey("contributors.id", ondelete="CASCADE"), primary_key=True),

    Column("community_id", ForeignKey("communities.id", ondelete="CASCADE"), primary_key=True)
)