"""
项目路由
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.project import Project, Character, Chapter, Foreshadowing
from ..schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectResponse,
    CharacterResponse, ChapterResponse, ForeshadowingResponse
)

router = APIRouter()


class ProjectDetail(ProjectResponse):
    """项目详情，包含关联数据"""
    characters: List[CharacterResponse] = []
    chapters: List[ChapterResponse] = []
    foreshadowings: List[ForeshadowingResponse] = []


@router.post("/", response_model=ProjectResponse, summary="创建项目")
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """创建一个新的写作项目"""
    db_project = Project(**project.model_dump())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@router.get("/", response_model=List[ProjectResponse], summary="列出所有项目")
def list_projects(db: Session = Depends(get_db)):
    """获取所有项目列表"""
    projects = db.query(Project).order_by(Project.updated_at.desc()).all()
    return projects


@router.get("/{project_id}", response_model=ProjectDetail, summary="获取项目详情")
def get_project(project_id: int, db: Session = Depends(get_db)):
    """
    获取项目详情，包含：
    - 项目基本信息
    - 角色列表
    - 章节列表
    - 伏笔列表
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    return project


@router.put("/{project_id}", response_model=ProjectResponse, summary="更新项目")
def update_project(project_id: int, project: ProjectUpdate, db: Session = Depends(get_db)):
    """更新项目信息"""
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="项目不存在")

    update_data = project.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_project, key, value)

    db.commit()
    db.refresh(db_project)
    return db_project


@router.delete("/{project_id}", summary="删除项目")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    """
    删除项目
    注意：会级联删除所有关联的章节、角色、伏笔
    """
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="项目不存在")

    db.delete(db_project)
    db.commit()
    return {"message": "项目已删除", "id": project_id}


@router.get("/{project_id}/stats", summary="获取项目统计")
def get_project_stats(project_id: int, db: Session = Depends(get_db)):
    """获取项目的统计数据"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 统计章节数和字数
    chapters = db.query(Chapter).filter(Chapter.project_id == project_id).all()
    total_words = sum(len(ch.content or "") for ch in chapters)

    # 统计角色数
    character_count = db.query(Character).filter(Character.project_id == project_id).count()

    # 统计伏笔
    foreshadowings = db.query(Foreshadowing).filter(Foreshadowing.project_id == project_id).all()
    planted_count = sum(1 for f in foreshadowings if f.status == "planted")
    recalled_count = sum(1 for f in foreshadowings if f.status == "recalled")

    return {
        "project_id": project_id,
        "chapter_count": len(chapters),
        "total_words": total_words,
        "target_words": project.target_word_count,
        "progress": round(total_words / project.target_word_count * 100, 1) if project.target_word_count else 0,
        "character_count": character_count,
        "foreshadowing_stats": {
            "planted": planted_count,
            "recalled": recalled_count,
            "total": len(foreshadowings)
        }
    }