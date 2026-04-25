
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from bot.database import Base


class ApplicationStatus:

    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELED = "canceled"


class Application(Base):

    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        SQLEnum(
            ApplicationStatus.PENDING,
            ApplicationStatus.CONFIRMED,
            ApplicationStatus.CANCELED,
            name="application_status",
        ),
        default=ApplicationStatus.PENDING,
        nullable=False,
    )
    appointment_datetime: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="applications")
    photos: Mapped[list["ApplicationPhoto"]] = relationship(
        "ApplicationPhoto", back_populates="application", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return (
            f"<Application(id={self.id}, name='{self.name}', status='{self.status}')>"
        )


class ApplicationPhoto(Base):

    __tablename__ = "application_photos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    application_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("applications.id", ondelete="CASCADE"), nullable=False
    )
    file_id: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    application: Mapped["Application"] = relationship(
        "Application", back_populates="photos"
    )

    def __repr__(self) -> str:
        return f"<ApplicationPhoto(id={self.id}, application_id={self.application_id})>"
