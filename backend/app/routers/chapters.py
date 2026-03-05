"""
章节路由
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models.project import Project, Chapter, Character
from ..schemas.project import ChapterCreate, ChapterUpdate, ChapterResponse
from ..services import generate_chapter

router = APIRouter()


@router.post("/project/{project_id}", response_model=ChapterResponse, summary="创建章节")
def create_chapter(project_id: int, chapter: ChapterCreate, db: Session = Depends(get_db)):
    """
    在指定项目下创建新章节

    - project_id: 项目 ID
    - chapter_number: 章节序号
    - title: 章节标题（可选）
    - outline: 章节大纲（可选）
    """
    # 检查项目是否存在
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 检查章节号是否已存在
    existing = db.query(Chapter).filter(
        Chapter.project_id == project_id,
        Chapter.chapter_number == chapter.chapter_number
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"章节 {chapter.chapter_number} 已存在")

    # 创建章节
    chapter_data = chapter.model_dump()
    chapter_data["project_id"] = project_id
    db_chapter = Chapter(**chapter_data)
    db.add(db_chapter)
    db.commit()
    db.refresh(db_chapter)
    return db_chapter


@router.get("/project/{project_id}", response_model=List[ChapterResponse], summary="列出章节")
def list_chapters(project_id: int, db: Session = Depends(get_db)):
    """获取项目的所有章节，按章节号排序"""
    chapters = db.query(Chapter).filter(
        Chapter.project_id == project_id
    ).order_by(Chapter.chapter_number).all()
    return chapters


@router.get("/{chapter_id}", response_model=ChapterResponse, summary="获取章节详情")
def get_chapter(chapter_id: int, db: Session = Depends(get_db)):
    """获取单个章节的详细信息"""
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not chapter:
        raise HTTPException(status_code=404, detail="章节不存在")
    return chapter


@router.put("/{chapter_id}", response_model=ChapterResponse, summary="更新章节")
def update_chapter(chapter_id: int, chapter: ChapterUpdate, db: Session = Depends(get_db)):
    """
    更新章节内容

    可更新字段：
    - title: 标题
    - outline: 大纲
    - content: 正文内容
    - status: 状态 (outline/draft/revised/final)
    - metrics: 质量指标
    """
    db_chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not db_chapter:
        raise HTTPException(status_code=404, detail="章节不存在")

    update_data = chapter.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_chapter, key, value)

    db.commit()
    db.refresh(db_chapter)
    return db_chapter


@router.delete("/{chapter_id}", summary="删除章节")
def delete_chapter(chapter_id: int, db: Session = Depends(get_db)):
    """删除指定章节"""
    db_chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not db_chapter:
        raise HTTPException(status_code=404, detail="章节不存在")

    chapter_number = db_chapter.chapter_number
    db.delete(db_chapter)
    db.commit()
    return {"message": f"章节 {chapter_number} 已删除", "id": chapter_id}


@router.post("/{chapter_id}/generate", summary="AI生成章节内容")
def ai_generate_chapter(
    chapter_id: int,
    include_characters: bool = True,
    db: Session = Depends(get_db)
):
    """
    使用 AI 根据大纲生成本章内容

    - chapter_id: 章节 ID
    - include_characters: 是否包含角色信息（默认是）
    """
    # 获取章节
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not chapter:
        raise HTTPException(status_code=404, detail="章节不存在")

    if not chapter.outline:
        raise HTTPException(status_code=400, detail="章节大纲为空，无法生成内容")

    # 获取项目信息
    project = db.query(Project).filter(Project.id == chapter.project_id).first()

    # 构建项目上下文
    project_context = f"""
    小说类型：{project.genre or '未指定'}
    核心设定：{project.premise or '未指定'}
    """

    # 如果需要角色信息
    if include_characters:
        characters = db.query(Character).filter(
            Character.project_id == chapter.project_id
        ).all()
        if characters:
            char_info = "\n".join([
                f"- {c.name}（{c.role}）：{c.personality or ''} {c.speech_style or ''}"
                for c in characters
            ])
            project_context += f"\n主要角色：\n{char_info}"

    # 调用 AI 生成
    try:
        content = generate_chapter(
            outline=chapter.outline,
            project_context=project_context
        )

        # 更新章节内容
        chapter.content = content
        chapter.status = "draft"
        db.commit()
        db.refresh(chapter)

        return {
            "chapter_id": chapter_id,
            "content": content,
            "word_count": len(content),
            "status": "draft"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 生成失败：{str(e)}")


@router.post("/{chapter_id}/append", summary="追加内容到章节")
def append_chapter_content(
    chapter_id: int,
    content: str,
    db: Session = Depends(get_db)
):
    """追加内容到章节末尾"""
    db_chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not db_chapter:
        raise HTTPException(status_code=404, detail="章节不存在")

    db_chapter.content = (db_chapter.content or "") + content
    db.commit()
    db.refresh(db_chapter)

    return {
        "chapter_id": chapter_id,
        "new_length": len(db_chapter.content)
    }