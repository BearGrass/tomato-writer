from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base
import enum


class ChapterStatus(str, enum.Enum):
    outline = "outline"
    draft = "draft"
    revised = "revised"
    final = "final"


class CharacterRole(str, enum.Enum):
    protagonist = "protagonist"
    supporting = "supporting"
    antagonist = "antagonist"


class ForeshadowingStatus(str, enum.Enum):
    planted = "planted"
    recalled = "recalled"
    abandoned = "abandoned"


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    genre = Column(String(100), nullable=True)
    premise = Column(Text, nullable=True)
    target_word_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    characters = relationship("Character", back_populates="project", cascade="all, delete-orphan")
    chapters = relationship("Chapter", back_populates="project", cascade="all, delete-orphan")
    foreshadowings = relationship("Foreshadowing", back_populates="project", cascade="all, delete-orphan")


class Character(Base):
    __tablename__ = "characters"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String(100), nullable=False)
    role = Column(Enum(CharacterRole), default=CharacterRole.supporting)
    personality = Column(Text, nullable=True)
    background = Column(Text, nullable=True)
    speech_style = Column(Text, nullable=True)
    current_status = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="characters")


class Chapter(Base):
    __tablename__ = "chapters"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    chapter_number = Column(Integer, nullable=False)
    title = Column(String(255), nullable=True)
    outline = Column(Text, nullable=True)
    content = Column(Text, nullable=True)
    status = Column(Enum(ChapterStatus), default=ChapterStatus.outline)
    metrics = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="chapters")
    scenes = relationship("Scene", back_populates="chapter", cascade="all, delete-orphan")


class Scene(Base):
    __tablename__ = "scenes"

    id = Column(Integer, primary_key=True, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=False)
    scene_number = Column(Integer, nullable=False)
    content = Column(Text, nullable=True)
    characters = Column(JSON, nullable=True)  # List of character IDs
    emotion = Column(String(50), nullable=True)
    purpose = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    chapter = relationship("Chapter", back_populates="scenes")


class Foreshadowing(Base):
    __tablename__ = "foreshadowings"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    description = Column(Text, nullable=False)
    planted_at = Column(Integer, nullable=True)  # Chapter number
    recalled_at = Column(Integer, nullable=True)  # Chapter number
    status = Column(Enum(ForeshadowingStatus), default=ForeshadowingStatus.planted)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="foreshadowings")