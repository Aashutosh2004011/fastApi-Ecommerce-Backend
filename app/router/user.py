from fastapi import APIRouter,status,Depends,HTTPException
from ..database.schema import UserCreate,UserBase,Login,UserUpdate,TokenData
from ..database.model import User
from ..database.database import get_DB
from sqlalchemy.orm import Session,joinedload
from ..authentication.authentication import Hashing
from passlib.context import CryptContext
from sqlalchemy.future import select
from typing import List
from ..authentication.authentication import get_current_user
from datetime import datetime

router = APIRouter(
    tags=['/user'],
    prefix='/user'
)

@router.post('',response_model=UserBase)
async def create_user(request : UserCreate,db : Session = Depends(get_DB)):

    is_user_already_reg = await db.execute(select(User).where(User.email == request.email))
    already_reg_data = is_user_already_reg.scalars().first()

    if already_reg_data:
        raise HTTPException(status_code=status.HTTP_208_ALREADY_REPORTED,detail='This email is already registerd with us')
    
    hashed_password = Hashing(request.password)
    
    user_data = User(
        first_name=request.first_name,
        last_name=request.last_name,
        email=request.email,
        password=hashed_password,
        phone_number=request.phone_number,
        address=request.address,
        city=request.city,
        state=request.state,
        country=request.country,
        zip_code=request.zip_code,
        created_at=request.created_at if hasattr(request, 'created_at') else None,
        updated_at=request.updated_at if hasattr(request, 'updated_at') else None
    )
    
    db.add(user_data)
    await db.commit()
    await db.refresh(user_data)
    return user_data

@router.get('',response_model=List[UserBase])
async def get_all_user(db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    all_user = await db.execute(select(User))
    all_user_data = all_user.scalars().all()

    return all_user_data

@router.get('/{id}',response_model=UserBase)
async def get_particular_user(id : int,db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    all_user = await db.execute(select(User).where(User.user_id == id))
    all_user_data = all_user.scalars().first()

    return all_user_data

@router.put('/{id}',response_model=UserBase)
async def update_particular_user(id : int,request : UserUpdate,db :Session = Depends(get_DB), current_user : TokenData = Depends(get_current_user)):
    all_user = await db.execute(select(User).where(User.user_id == id))
    user_data = all_user.scalars().first()

    if not user_data:
        HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='This user is not registered')
    if request.first_name is not None:
        user_data.first_name = request.first_name
    if request.last_name is not None:
        user_data.last_name = request.last_name
    if request.phone_number is not None:
        user_data.phone_number = request.phone_number
    if request.address is not None:
        user_data.address = request.address
    if request.city is not None:
        user_data.city = request.city
    if request.state is not None:
        user_data.state = request.state
    if request.country is not None:
        user_data.country = request.country
    if request.zip_code is not None:
        user_data.zip_code = request.zip_code
    user_data.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(user_data)

    return user_data

@router.delete('/{id}')
async def delete_user(iid : int,db : Session = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    result = await db.execute(select(User).where(User.user_id == id))
    user_data = result.scalars().first()

    if not user_data:
        HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='User not found for deletion , please send valid user')
    
    await db.delete(user_data)
    db.commit()
    
    return {"message" : 'User Deletion Successful'}
