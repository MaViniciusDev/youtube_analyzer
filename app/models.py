from datetime import datetime, date
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Boolean, ForeignKey, DateTime, Date, BigInteger, JSON,
    Text, UniqueConstraint, LargeBinary
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func

class Base(DeclarativeBase):
    pass

class GoogleIdentity(Base):
    __tablename__ = "google_identities"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)

    # Encrypted Refresh Token (using cryptography Fernet)
    token_blob: Mapped[bytes] = mapped_column(LargeBinary)

    # 'writer' or 'channel'
    identity_type: Mapped[str] = mapped_column(String, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    channels: Mapped[List["Channel"]] = relationship("Channel", back_populates="identity")


class Channel(Base):
    __tablename__ = "channels"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    identity_id: Mapped[int] = mapped_column(ForeignKey("google_identities.id"), nullable=False)

    youtube_channel_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    title: Mapped[str] = mapped_column(String)

    # ID of the Google Sheet for this channel
    spreadsheet_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    identity: Mapped["GoogleIdentity"] = relationship("GoogleIdentity", back_populates="channels")
    videos: Mapped[List["Video"]] = relationship("Video", back_populates="channel")


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    channel_id: Mapped[int] = mapped_column(ForeignKey("channels.id"), nullable=False)

    youtube_video_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    title: Mapped[str] = mapped_column(String)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    duration: Mapped[Optional[str]] = mapped_column(String, nullable=True) # ISO 8601 duration
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    channel: Mapped["Channel"] = relationship("Channel", back_populates="videos")
    metrics: Mapped[List["VideoMetric"]] = relationship("VideoMetric", back_populates="video")


class VideoMetric(Base):
    __tablename__ = "video_metrics"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id"), nullable=False)

    date: Mapped[date] = mapped_column(Date, nullable=False)

    views: Mapped[int] = mapped_column(BigInteger, default=0)
    watch_time_hours: Mapped[float] = mapped_column(default=0.0)
    subscribers_gained: Mapped[int] = mapped_column(Integer, default=0)
    estimated_revenue: Mapped[float] = mapped_column(default=0.0)
    likes: Mapped[int] = mapped_column(Integer, default=0)
    comments: Mapped[int] = mapped_column(Integer, default=0)
    shares: Mapped[int] = mapped_column(Integer, default=0)

    video: Mapped["Video"] = relationship("Video", back_populates="metrics")

    __table_args__ = (
        UniqueConstraint('video_id', 'date', name='uq_video_date_metric'),
    )
