from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.project import Scene
from ..schemas.project import SceneCreate, SceneUpdate, SceneResponse

router = APIRouter()


@router.get("/chapter/{chapter_id}", response_model=List[SceneResponse])
def get_scenes_by_chapter(chapter_id: int, db: Session = Depends(get_db)):
    """Get all scenes for a chapter"""
    scenes = db.query(Scene).filter(Scene.chapter_id == chapter_id).order_by(Scene.scene_number).all()
    return scenes


@router.get("/{scene_id}", response_model=SceneResponse)
def get_scene(scene_id: int, db: Session = Depends(get_db)):
    """Get a specific scene by ID"""
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")
    return scene


@router.post("/", response_model=SceneResponse)
def create_scene(scene: SceneCreate, db: Session = Depends(get_db)):
    """Create a new scene"""
    db_scene = Scene(**scene.model_dump())
    db.add(db_scene)
    db.commit()
    db.refresh(db_scene)
    return db_scene


@router.put("/{scene_id}", response_model=SceneResponse)
def update_scene(scene_id: int, scene: SceneUpdate, db: Session = Depends(get_db)):
    """Update a scene"""
    db_scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not db_scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    update_data = scene.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_scene, key, value)

    db.commit()
    db.refresh(db_scene)
    return db_scene


@router.delete("/{scene_id}")
def delete_scene(scene_id: int, db: Session = Depends(get_db)):
    """Delete a scene"""
    db_scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not db_scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    db.delete(db_scene)
    db.commit()
    return {"message": "Scene deleted successfully"}