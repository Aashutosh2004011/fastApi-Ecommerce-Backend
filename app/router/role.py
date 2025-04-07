from fastapi import FastAPI,Depends,status,HTTPException
from sqlalchemy.future import select
from sqlalchemy.orm import Session
from fastapi.routing import APIRouter
from ..database.database import get_DB
from ..database.model import Role
from ..database.schema import RoleBase,RoleCreate,RoleResponse,RoleUpdate,Login,TokenData
from typing import List
from ..authentication.authentication import get_current_user

router = APIRouter(prefix='/role',tags=['/role'])

@router.post('',response_model=RoleResponse)
async def create_role(request : RoleCreate,db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    new_role = Role(
        role_name=request.role_name,
        permissions=request.permissions
    )
    db.add(new_role)
    await db.commit()
    await db.refresh(new_role)
    return new_role

@router.get("/{id}", response_model=RoleResponse)
async def get_role_by_id(id: int, db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    role = await db.execute(select(Role).where(Role.role_id == id))
    role_data = role.scalars().first()
    if not role_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    return role_data

@router.get("/", response_model=List[RoleResponse])
async def get_all_roles(db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    roles = await db.execute(select(Role))
    return roles.scalars().all()

@router.put("/{id}", response_model=RoleResponse)
async def update_role(id: int, role_update: RoleUpdate, db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    role = await db.execute(select(Role).where(Role.role_id == id))
    role_data = role.scalars().first()
    
    if not role_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

    if role_update.role_name is not None:
        role_data.role_name = role_update.role_name
    if role_update.permissions is not None:
        role_data.permissions = role_update.permissions

    await db.commit()
    await db.refresh(role_data)
    return role_data

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(id: int, db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    role = await db.execute(select(Role).where(Role.role_id == id))
    role_data = role.scalars().first()

    if not role_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

    await db.delete(role_data)
    db.commit()
    return {"message": "Role deleted successfully"}
