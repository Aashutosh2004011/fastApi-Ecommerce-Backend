from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete, update,and_
from typing import List
from ..database.database import get_DB
from ..database.model import UserAddress, User
from ..database.schema import UserAddressCreate, UserAddressResponse, Login,TokenData,UserAddressBase,UserAddressSetDefault
from ..authentication.authentication import get_current_user

router = APIRouter(
    prefix='/address',
    tags=['Address']
)

# Create a new address
@router.post('/addresses', response_model=UserAddressResponse, status_code=status.HTTP_201_CREATED)
async def create_address(address: UserAddressBase, db: AsyncSession = Depends(get_DB), current_user: TokenData = Depends(get_current_user)):
    query_user = await db.execute(select(User).where(User.user_id == current_user.user.user_id))
    user = query_user.scalars().first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    new_address = UserAddress(
        user_id=current_user.user.user_id,
        address=address.address,
        city=address.city,
        state=address.state,
        country=address.country,
        zip_code=address.zip_code,
        is_default=address.is_default
    )

    db.add(new_address)
    await db.commit()
    await db.refresh(new_address)
    print("trueeeeee",new_address.is_default)
    if(new_address.is_default == True):
        print("🚀 ~ new_address.is_default:", new_address.is_default)
        await db.execute(
            update(UserAddress)
            .where(
                and_(
                    UserAddress.user_id == current_user.user.user_id, 
                    UserAddress.address_id != new_address.address_id
                )
            )
        .values(is_default=False)
    )
        
        await db.commit()
        print("🚀 ~ new_address.is_default:", new_address.is_default)
    return new_address

# Retrieve all addresses for a user
@router.get('', response_model=List[UserAddressResponse])
async def get_addresses(db: AsyncSession = Depends(get_DB), current_user: TokenData = Depends(get_current_user)):
    query = await db.execute(select(UserAddress).where(UserAddress.user_id == current_user.user.user_id))
    addresses = query.scalars().all()

    if not addresses:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No addresses found for the user")

    return addresses

# Retrieve a specific address by ID
@router.get('/addresses/{address_id}', response_model=UserAddressResponse)
async def get_address(address_id: int, db: AsyncSession = Depends(get_DB), current_user: TokenData = Depends(get_current_user)):
    query = await db.execute(select(UserAddress).where(UserAddress.address_id == address_id))
    address = query.scalars().first()

    if not address:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")

    return address

# Update an address
@router.put('/addresses/{address_id}', response_model=UserAddressResponse)
async def update_address(address_id: int, updated_address: UserAddressCreate, db: AsyncSession = Depends(get_DB), current_user: TokenData = Depends(get_current_user)):
    query = await db.execute(select(UserAddress).where(UserAddress.address_id == address_id))
    address = query.scalars().first()

    if not address:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")

    for key, value in updated_address.dict(exclude_unset=True).items():
        setattr(address, key, value)

    db.add(address)
    await db.commit()
    await db.refresh(address)

    return address

@router.put('/addresses/todefault/{address_id}')
async def update_address(address_id: int, is_default: UserAddressSetDefault, db: AsyncSession = Depends(get_DB), current_user: TokenData = Depends(get_current_user)):
    print("🚀 ~ toDefault:::::::::::::::::::::::::::::::::::", is_default)
    query = await db.execute(select(UserAddress).where(UserAddress.address_id == address_id))
    address = query.scalars().first()

    if not address:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")

    address.is_default = is_default.is_default

    await db.execute(
        update(UserAddress)
        .where(
            and_(
                UserAddress.user_id == current_user.user.user_id, 
                UserAddress.address_id != address_id
            )
        )
        .values(is_default=False)
    )

    await db.commit()
    await db.refresh(address)

    return address

# Delete an address
@router.delete('/addresses/{address_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_address(address_id: int, db: AsyncSession = Depends(get_DB), current_user: TokenData = Depends(get_current_user)):
    query = await db.execute(select(UserAddress).where(UserAddress.address_id == address_id))
    address = query.scalars().first()

    if not address:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")

    await db.execute(delete(UserAddress).where(UserAddress.address_id == address_id))
    await db.commit()

    return {"message": "Address deleted successfully"}
