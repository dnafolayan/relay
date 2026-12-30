import datetime

from app.models.base import Base
from app.models.school import School
from app.models.user import User
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates


class Invitation(Base):
    __tablename__ = "invitations"

    __table_args__ = (
        CheckConstraint(
            "accepted_at IS NULL OR revoked_at IS NULL",
            name="ck_invitations_not_accepted_and_revoked",
        ),
        CheckConstraint(
            "expires_at > created_at",
            name="ck_invitations_future_expiry",
        ),
        Index("ix_invitations_school_email", "school_id", "email"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    school_id: Mapped[int] = mapped_column(
        ForeignKey("schools.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    invited_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    expires_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    accepted_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    revoked_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    school: Mapped["School"] = relationship(
        "School", foreign_keys=[school_id], passive_deletes=True
    )
    inviter: Mapped["User"] = relationship(
        "User", foreign_keys=[invited_by], passive_deletes=True
    )

    @validates("email")
    def normalize_email(self, _key: str, email: str) -> str:
        return email.strip().lower()
