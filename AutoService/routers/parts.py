from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import crud
from schemas import PartCreate, PartResponse

router = APIRouter(prefix="/parts", tags=["parts"])

@router.post("/", response_model=PartResponse, status_code=status.HTTP_201_CREATED)
def create_part(part: PartCreate, db: Session = Depends(get_db)):
    return crud.create_part(db, part)

@router.get("/", response_model=List[PartResponse])
def list_parts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_parts(db, skip, limit)

@router.get("/{part_id}", response_model=PartResponse)
def get_part(part_id: int, db: Session = Depends(get_db)):
    db_part = crud.get_part(db, part_id)
    if not db_part:
        raise HTTPException(status_code=404, detail="Part not found")
    return db_part

@router.put("/{part_id}", response_model=PartResponse)
def update_part(part_id: int, part: PartCreate, db: Session = Depends(get_db)):
    db_part = crud.update_part(db, part_id, part)
    if not db_part:
        raise HTTPException(status_code=404, detail="Part not found")
    return db_part

@router.delete("/{part_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_part(part_id: int, db: Session = Depends(get_db)):
    if not crud.delete_part(db, part_id):
        raise HTTPException(status_code=404, detail="Part not found")
    return