from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, JSON, Text, ForeignKey, UniqueConstraint, func

class Base(DeclarativeBase): pass

class Entity(Base):
    __tablename__ = "entities"
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(160), unique=True)
    name: Mapped[str] = mapped_column(String(320))
    type: Mapped[str] = mapped_column(String(40))      # Academic | Industry | Gov | Nonprofit
    website: Mapped[str | None] = mapped_column(String(600))
    ror_id: Mapped[str | None] = mapped_column(String(64))
    country: Mapped[str | None] = mapped_column(String(64))
    city: Mapped[str | None] = mapped_column(String(128))
    domains: Mapped[dict] = mapped_column(JSON)        # list
    capabilities: Mapped[dict] = mapped_column(JSON)   # list
    compounds: Mapped[dict] = mapped_column(JSON)      # list
    earliest_year: Mapped[int | None] = mapped_column(Integer)
    stated_goals: Mapped[str | None] = mapped_column(Text)
    meta: Mapped[dict] = mapped_column(JSON, default={})   # publications/patents/grants ids etc.
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

class Source(Base):
    __tablename__ = "sources"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_id: Mapped[int] = mapped_column(ForeignKey("entities.id"))
    url: Mapped[str] = mapped_column(String(1200))
    field: Mapped[str] = mapped_column(String(80)) # capabilities/stated_goals/etc
    quote: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column()
    first_seen: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    last_seen: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
    __table_args__ = (UniqueConstraint("entity_id","url","field", name="uq_source_entity_url_field"),)