from fastapi import APIRouter,status,Depends,HTTPException
from ..database.schema import Token
from ..database.model import User
from ..database.database import get_DB
from sqlalchemy.orm import Session,joinedload
from ..authentication.authentication import Verify,create_access_token
from passlib.context import CryptContext
from sqlalchemy.future import select
from fastapi.security import OAuth2PasswordRequestForm


router = APIRouter(
    tags=['/login'],
    prefix='/login'
)

@router.post('')
async def login_user(request : OAuth2PasswordRequestForm = Depends(),db :Session = Depends(get_DB)):
    print("🚀 ~ request:", request)
    found_one = await db.execute(select(User).where(User.email == request.username))
    user_found = found_one.scalars().first()
    print("🚀 ~ user_found:", user_found.user_id)
    if not user_found:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Looks like you are not registered")
    if not Verify(request.password,user_found.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Looks like you have entered wrong password")
    access_token = create_access_token(
        data={"sub": request.username}
    )
    print("yyyyy",access_token)
    return Token(access_token=access_token, token_type="bearer",user_id=user_found.user_id)

    