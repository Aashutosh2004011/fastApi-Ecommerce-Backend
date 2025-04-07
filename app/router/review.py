from fastapi import FastAPI,Depends,status,HTTPException
from fastapi.routing import APIRouter
from ..database.database import get_DB
from ..authentication.authentication import get_current_user
from sqlalchemy.future import select
from ..database.model import Review,Product,User
from ..database.schema import ReviewCreate,ReviewBase,ReviewUpdate,ReviewResponse,Login,TokenData
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import delete
router = APIRouter(
    prefix='/review',
    tags=['preview']
)

@router.post('',response_model=ReviewResponse)
async def postReview(request : ReviewCreate,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    set_Data = Review(
        product_id = request.product_id,
        user_id = request.user_id,
        rating = request.rating,
        review_text = request.review_text
    )
    db.add(set_Data)
    await db.commit()
    await db.refresh(set_Data)

    got_data = await db.execute(
       ( select(Review).options(selectinload(Review.product),selectinload(Review.user)).where(Review.review_id == set_Data.review_id))
    )

    already_existing_product= got_data.scalars().first()
    print("ththtyjyjyyjyjyjthththththth" , already_existing_product.product.product_name)
    return {
        "review_id" : already_existing_product.review_id,
        "created_at" : already_existing_product.created_at ,
        "product_id" : already_existing_product.product_id,
        "user_id" : already_existing_product.user_id,
        "rating" : already_existing_product.rating,
        "review_text" : already_existing_product.review_text,
        "product" : {
            "product_id": already_existing_product.product.product_id,
            "category_id": already_existing_product.product.category_id,
            "product_name": already_existing_product.product.product_name,
            "description": already_existing_product.product.description,
        },
        "user" : {
            "first_name" : already_existing_product.user.first_name,
            "last_name" : already_existing_product.user.last_name
        }
            }

@router.put('/{id}')
async def update_review(request : ReviewUpdate,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    got_review_query = await db.execute(select(Review).where(Review.review_id == id))
    got_review = got_review_query.scalars().first()

    if not got_review:
        HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Review Not Found')
    
    got_review.rating = request.rating,
    got_review.review_text = request.review_text

    await db.commit()
    await db.refresh(got_review)

    return {"detail" : 'Review has been updated'}

@router.delete('/{id}')
async def delete_review(id : int ,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    delete_query = delete(select(Review).where(Review.review_id == id))
    execute_delete_query = await db.execute(delete_query)
    await db.commit()
    if not execute_delete_query:
        HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='the review is not deleted')
    return {"detail" : "Deleted Sucessfully"}
    
@router.get('/{id}',response_model=ReviewResponse)
async def get_by_id_review(id : int ,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):

    delete_query =  await db.execute(
       ( select(Review).options(selectinload(Review.product),selectinload(Review.user)).where(Review.review_id == id))
    )
    execute_delete_query =  delete_query.scalars().first()
    print("ieoieoeioeioeieoieoeieoeieoeieoei",execute_delete_query)   


    if not execute_delete_query:
       raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='the review is not deleted')
    

    return {
        "review_id" : execute_delete_query.review_id,
        "created_at" : execute_delete_query.created_at ,
        "product_id" : execute_delete_query.product_id,
        "user_id" : execute_delete_query.user_id,
        "rating" : execute_delete_query.rating,
        "review_text" : execute_delete_query.review_text,
        "product" : {
            "product_id": execute_delete_query.product.product_id,
            "category_id": execute_delete_query.product.category_id,
            "product_name": execute_delete_query.product.product_name,
            "description": execute_delete_query.product.description,
        },
        "user" : {
            "first_name" : execute_delete_query.user.first_name,
            "last_name" : execute_delete_query.user.last_name
        }
            }