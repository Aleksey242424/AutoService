from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Mechanic
from schemas import MechanicCreate, MechanicResponse

router = APIRouter(prefix="/mechanics", tags=["mechanics"])

@router.post("/", response_model=MechanicResponse, status_code=status.HTTP_201_CREATED)
def create_mechanic(mechanic: MechanicCreate, db: Session = Depends(get_db)):
    db_mechanic = Mechanic(**mechanic.model_dump())
    db.add(db_mechanic)
    db.commit()
    db.refresh(db_mechanic)
    return db_mechanic

@router.get("/", response_model=List[MechanicResponse])
def list_mechanics(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Mechanic).offset(skip).limit(limit).all()

@router.get("/{mechanic_id}", response_model=MechanicResponse)
def get_mechanic(mechanic_id: int, db: Session = Depends(get_db)):
    mechanic = db.query(Mechanic).filter(Mechanic.id == mechanic_id).first()
    if not mechanic:
        raise HTTPException(status_code=404, detail="Mechanic not found")
    return mechanic

@router.put("/{mechanic_id}", response_model=MechanicResponse)
def update_mechanic(mechanic_id: int, mechanic: MechanicCreate, db: Session = Depends(get_db)):
    db_mechanic = db.query(Mechanic).filter(Mechanic.id == mechanic_id).first()
    if not db_mechanic:
        raise HTTPException(status_code=404, detail="Mechanic not found")
    for key, value in mechanic.model_dump().items():
        setattr(db_mechanic, key, value)
    db.commit()
    db.refresh(db_mechanic)
    return db_mechanic

@router.delete("/{mechanic_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mechanic(mechanic_id: int, db: Session = Depends(get_db)):
    mechanic = db.query(Mechanic).filter(Mechanic.id == mechanic_id).first()
    if not mechanic:
        raise HTTPException(status_code=404, detail="Mechanic not found")
    db.delete(mechanic)
    db.commit()
    return