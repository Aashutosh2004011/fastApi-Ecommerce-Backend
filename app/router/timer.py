from fastapi import FastAPI,APIRouter,HTTPException,Depends
from sqlalchemy import and_
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete
from ..database.model import UserView,Product,User
from ..database.database import get_DB
from ..database.schema import UserViewCreate,TokenData
from ..authentication.authentication import get_current_user
import datetime

router = APIRouter(
    prefix='/view',
    tags=['Viewed']
)


@router.post('')
async def the_data_view_store(request : UserViewCreate,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    print("🚀 ~ request:", request)
    new_view = UserView(
    user_id=current_user.user.user_id,
    product_id=request.product_id,
    view_timestamp=datetime.datetime.now(),
    duration=request.duration
    )
    db.add(new_view)
    
    await db.commit()
    await db.refresh(new_view)
    
    return {"message" : "success"}