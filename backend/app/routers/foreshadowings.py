from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.project import Foreshadowing
from ..schemas.project import ForeshadowingCreate, ForeshadowingUpdate, ForeshadowingResponse

router = APIRouter()


@router.get("/project/{project_id}", response_model=List[ForeshadowingResponse])
def get_foreshadowings_by_project(project_id: int, db: Session = Depends(get_db)):
    """Get all foreshadowings for a project"""
    foreshadowings = db.query(Foreshadowing).filter(Foreshadowing.project_id == project_id).all()
    return foreshadowings


@router.get("/{foreshadowing_id}", response_model=ForeshadowingResponse)
def get_foreshadowing(foreshadowing_id: int, db: Session = Depends(get_db)):
    """Get a specific foreshadowing by ID"""
    foreshadowing = db.query(Foreshadowing).filter(Foreshadowing.id == foreshadowing_id).first()
    if not foreshadowing:
        raise HTTPException(status_code=404, detail="Foreshadowing not found")
    return foreshadowing


@router.post("/", response_model=ForeshadowingResponse)
def create_foreshadowing(foreshadowing: ForeshadowingCreate, db: Session = Depends(get_db)):
    """Create a new foreshadowing"""
    db_foreshadowing = Foreshadowing(**foreshadowing.model_dump())
    db.add(db_foreshadowing)
    db.commit()
    db.refresh(db_foreshadowing)
    return db_foreshadowing


@router.put("/{foreshadowing_id}", response_model=ForeshadowingResponse)
def update_foreshadowing(foreshadowing_id: int, foreshadowing: ForeshadowingUpdate, db: Session = Depends(get_db)):
    """Update a foreshadowing"""
    db_foreshadowing = db.query(Foreshadowing).filter(Foreshadowing.id == foreshadowing_id).first()
    if not db_foreshadowing:
        raise HTTPException(status_code=404, detail="Foreshadowing not found")

    update_data = foreshadowing.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_foreshadowing, key, value)

    db.commit()
    db.refresh(db_foreshadowing)
    return db_foreshadowing


@router.delete("/{foreshadowing_id}")
def delete_foreshadowing(foreshadowing_id: int, db: Session = Depends(get_db)):
    """Delete a foreshadowing"""
    db_foreshadowing = db.query(Foreshadowing).filter(Foreshadowing.id == foreshadowing_id).first()
    if not db_foreshadowing:
        raise HTTPException(status_code=404, detail="Foreshadowing not found")

    db.delete(db_foreshadowing)
    db.commit()
    return {"message": "Foreshadowing deleted successfully"}