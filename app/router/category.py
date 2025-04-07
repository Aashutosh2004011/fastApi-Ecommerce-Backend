from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.future import select
from typing import List
from ..database.database import get_DB
from ..database.model import Category  # SQLAlchemy Category model
from ..database.schema import CategoryCreate, CategoryUpdate, CategoryResponse,Login,TokenData # Pydantic models
from ..authentication.authentication import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(
    tags=["categories"],
    prefix="/categories"
)


@router.post('',response_model=CategoryResponse)
async def create_category(request: CategoryCreate,db :AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    # if request.parent_id is not None:
    #     parent_category = await db.execute(Category).filter(Category.category_id == request.parent_id).first()
    #     if parent_category is None:
    #         raise HTTPException(
    #             status_code=status.HTTP_400_BAD_REQUEST,
    #             detail="The specified parent_id does not exist."
    #         )
    new_category = Category(
        category_name=request.category_name,
        description=request.description,
        parent_id=request.parent_id
    )

    db.add(new_category)
    await db.commit()
    await db.refresh(new_category)

    return new_category

@router.get('/{id}',response_model=CategoryResponse)
async def get_by_id(id : int,db : Session = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    category = await db.execute(select(Category).where(Category.category_id == id))
    category_data = category.scalars().first()

    if not category_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    
    return category_data

@router.get('',response_model=List[CategoryResponse])
async def get_all_category(db : Session = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    categories = await db.execute(select(Category))
    category_data = categories.scalars().all()
    return category_data

@router.put('/{id}',response_model=CategoryResponse)
async def update_category(id: int, category_update: CategoryUpdate, db: Session = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    category = await db.execute(select(Category).where(Category.category_id == id))
    category_data = category.scalars().first()

    if not category_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    if category_update.category_name is not None:
        category_data.category_name = category_update.category_name
    if category_update.description is not None:
        category_data.description = category_update.description
    if category_update.parent_id is not None:
        category_data.parent_id = category_update.parent_id

    await db.commit()
    await db.refresh(category_data)
    return category_data

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(id: int, db: Session = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    category = await db.execute(select(Category).where(Category.category_id == id))
    category_data = category.scalars().first()

    if not category_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    await db.delete(category_data)
    db.commit()
    return {"message": "Category deleted successfully"}

