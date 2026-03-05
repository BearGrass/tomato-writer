from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


# Enums
class ChapterStatus(str, Enum):
    outline = "outline"
    draft = "draft"
    revised = "revised"
    final = "final"


class CharacterRole(str, Enum):
    protagonist = "protagonist"
    supporting = "supporting"
    antagonist = "antagonist"


class ForeshadowingStatus(str, Enum):
    planted = "planted"
    recalled = "recalled"
    abandoned = "abandoned"


# Project Schemas
class ProjectBase(BaseModel):
    title: str
    genre: Optional[str] = None
    premise: Optional[str] = None
    target_word_count: Optional[int] = 0


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    genre: Optional[str] = None
    premise: Optional[str] = None
    target_word_count: Optional[int] = None


class ProjectResponse(ProjectBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Character Schemas
class CharacterBase(BaseModel):
    name: str
    role: Optional[CharacterRole] = CharacterRole.supporting
    personality: Optional[str] = None
    background: Optional[str] = None
    speech_style: Optional[str] = None
    current_status: Optional[Dict[str, Any]] = None


class CharacterCreate(CharacterBase):
    project_id: int


class CharacterUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[CharacterRole] = None
    personality: Optional[str] = None
    background: Optional[str] = None
    speech_style: Optional[str] = None
    current_status: Optional[Dict[str, Any]] = None


class CharacterResponse(CharacterBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Chapter Schemas
class ChapterBase(BaseModel):
    chapter_number: int
    title: Optional[str] = None
    outline: Optional[str] = None
    content: Optional[str] = None
    status: Optional[ChapterStatus] = ChapterStatus.outline
    metrics: Optional[Dict[str, Any]] = None


class ChapterCreate(ChapterBase):
    project_id: int


class ChapterUpdate(BaseModel):
    chapter_number: Optional[int] = None
    title: Optional[str] = None
    outline: Optional[str] = None
    content: Optional[str] = None
    status: Optional[ChapterStatus] = None
    metrics: Optional[Dict[str, Any]] = None


class ChapterResponse(ChapterBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Scene Schemas
class SceneBase(BaseModel):
    scene_number: int
    content: Optional[str] = None
    characters: Optional[List[int]] = None
    emotion: Optional[str] = None
    purpose: Optional[str] = None


class SceneCreate(SceneBase):
    chapter_id: int


class SceneUpdate(BaseModel):
    scene_number: Optional[int] = None
    content: Optional[str] = None
    characters: Optional[List[int]] = None
    emotion: Optional[str] = None
    purpose: Optional[str] = None


class SceneResponse(SceneBase):
    id: int
    chapter_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Foreshadowing Schemas
class ForeshadowingBase(BaseModel):
    description: str
    planted_at: Optional[int] = None
    recalled_at: Optional[int] = None
    status: Optional[ForeshadowingStatus] = ForeshadowingStatus.planted


class ForeshadowingCreate(ForeshadowingBase):
    project_id: int


class ForeshadowingUpdate(BaseModel):
    description: Optional[str] = None
    planted_at: Optional[int] = None
    recalled_at: Optional[int] = None
    status: Optional[ForeshadowingStatus] = None


class ForeshadowingResponse(ForeshadowingBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True