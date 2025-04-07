from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.future import select
from typing import List
from ..database.database import get_DB
from ..authentication.authentication import get_current_user
from ..database.model import UserRole  # SQLAlchemy UserRole model
from ..database.schema import UserRoleCreate, UserRoleUpdate, UserRoleResponse,Login,TokenData

router = APIRouter(prefix='/userrole',tags=['/userrole'])

@router.post("/", response_model=UserRoleResponse, status_code=status.HTTP_201_CREATED)
async def create_user_role(user_role: UserRoleCreate, db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    new_user_role = UserRole(user_id=user_role.user_id, role_id=user_role.role_id)
    db.add(new_user_role)
    db.commit()
    db.refresh(new_user_role)
    return new_user_role

@router.get("/{user_role_id}", response_model=UserRoleResponse)
async def get_user_role_by_id(user_role_id: int, db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    user_role = await db.execute(select(UserRole).where(UserRole.user_role_id == user_role_id))
    user_role_data = user_role.scalars().first()
    if not user_role_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="UserRole not found")
    return user_role_data

@router.get("/", response_model=List[UserRoleResponse])
async def get_all_user_roles(db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    user_roles = await db.execute(select(UserRole))
    return user_roles.scalars().all()

@router.put("/{user_role_id}", response_model=UserRoleResponse)
async def update_user_role(user_role_id: int, user_role_update: UserRoleUpdate, db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    user_role = await db.execute(select(UserRole).where(UserRole.user_role_id == user_role_id))
    user_role_data = user_role.scalars().first()

    if not user_role_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="UserRole not found")

    if user_role_update.user_id is not None:
        user_role_data.user_id = user_role_update.user_id
    if user_role_update.role_id is not None:
        user_role_data.role_id = user_role_update.role_id

    db.commit()
    db.refresh(user_role_data)
    return user_role_data

@router.delete("/{user_role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_role(user_role_id: int, db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    user_role = await db.execute(select(UserRole).where(UserRole.user_role_id == user_role_id))
    user_role_data = user_role.scalars().first()

    if not user_role_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="UserRole not found")

    await db.delete(user_role_data)
    db.commit()
    return {"message": "UserRole deleted successfully"}

