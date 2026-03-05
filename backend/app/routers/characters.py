"""
角色路由
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.project import Project, Character
from ..schemas.project import CharacterCreate, CharacterUpdate, CharacterResponse

router = APIRouter()


@router.post("/project/{project_id}", response_model=CharacterResponse, summary="创建角色")
def create_character(project_id: int, character: CharacterCreate, db: Session = Depends(get_db)):
    """
    在指定项目下创建新角色

    - name: 角色名称（必填）
    - role: 角色类型 (protagonist/supporting/antagonist)
    - personality: 性格特点
    - background: 背景故事
    - speech_style: 说话风格
    - current_status: 当前状态
    """
    # 检查项目是否存在
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 创建角色
    character_data = character.model_dump()
    character_data["project_id"] = project_id
    db_character = Character(**character_data)
    db.add(db_character)
    db.commit()
    db.refresh(db_character)
    return db_character


@router.get("/project/{project_id}", response_model=List[CharacterResponse], summary="列出角色")
def list_characters(project_id: int, db: Session = Depends(get_db)):
    """获取项目的所有角色"""
    characters = db.query(Character).filter(
        Character.project_id == project_id
    ).all()
    return characters


@router.get("/{character_id}", response_model=CharacterResponse, summary="获取角色详情")
def get_character(character_id: int, db: Session = Depends(get_db)):
    """获取单个角色的详细信息"""
    character = db.query(Character).filter(Character.id == character_id).first()
    if not character:
        raise HTTPException(status_code=404, detail="角色不存在")
    return character


@router.put("/{character_id}", response_model=CharacterResponse, summary="更新角色")
def update_character(character_id: int, character: CharacterUpdate, db: Session = Depends(get_db)):
    """
    更新角色信息

    可更新字段：
    - name: 名称
    - role: 角色类型
    - personality: 性格
    - background: 背景
    - speech_style: 说话风格
    - current_status: 当前状态
    """
    db_character = db.query(Character).filter(Character.id == character_id).first()
    if not db_character:
        raise HTTPException(status_code=404, detail="角色不存在")

    update_data = character.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_character, key, value)

    db.commit()
    db.refresh(db_character)
    return db_character


@router.delete("/{character_id}", summary="删除角色")
def delete_character(character_id: int, db: Session = Depends(get_db)):
    """删除指定角色"""
    db_character = db.query(Character).filter(Character.id == character_id).first()
    if not db_character:
        raise HTTPException(status_code=404, detail="角色不存在")

    name = db_character.name
    db.delete(db_character)
    db.commit()
    return {"message": f"角色 '{name}' 已删除", "id": character_id}


@router.get("/project/{project_id}/format", summary="获取格式化的角色信息")
def get_formatted_characters(project_id: int, db: Session = Depends(get_db)):
    """
    获取格式化的角色信息，用于 AI 调用

    返回格式：
    - 角色名（角色类型）：性格描述 说话风格
    """
    characters = db.query(Character).filter(
        Character.project_id == project_id
    ).all()

    if not characters:
        return {"formatted": ""}

    lines = []
    for c in characters:
        role_map = {
            "protagonist": "主角",
            "supporting": "配角",
            "antagonist": "反派"
        }
        role_text = role_map.get(c.role, c.role)
        line = f"- {c.name}（{role_text}）"
        if c.personality:
            line += f"：{c.personality}"
        if c.speech_style:
            line += f" {c.speech_style}"
        lines.append(line)

    return {"formatted": "\n".join(lines)}