from fastapi  import FastAPI,Depends,status,HTTPException
from fastapi.routing import APIRouter
from sqlalchemy import delete
from sqlalchemy.future import select
from ..database.database import get_DB
from ..authentication.authentication import get_current_user
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from ..database.model import Wishlist,WishlistItem,User
from ..database.schema import WishlistBase,WishlistItemBase,WishListCreate,Login,TokenData



router = APIRouter(
    prefix='/wishlist',
    tags=['wishlist']
)

@router.post('')
async def create_wishlist(request : WishListCreate,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    check_user_data_query = await db.execute(select(User).where(User.email == current_user.email))
    check_data_user = check_user_data_query.scalars().first()

    if not check_data_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail='You have to login first')

    check_wishlist_exists_query = await db.execute(select(Wishlist).options(selectinload(Wishlist.wishlist_items)).where(Wishlist.user_id == check_data_user.user_id))
    check_wishlist_exists = check_wishlist_exists_query.scalars().first()

    if check_wishlist_exists:
        for items in check_wishlist_exists.wishlist_items:
            if items.product_id == request.product_id:
                raise HTTPException(status_code=status.HTTP_208_ALREADY_REPORTED, detail="Product is already available in wishlist")
        add_wishlistItem = WishlistItem(
            wishlist_id = check_wishlist_exists.wishlist_id,
            product_id = request.product_id,
        )
        db.add(add_wishlistItem)
        await db.commit()
        await db.refresh(add_wishlistItem)

        await db.refresh(check_wishlist_exists)

        query = (
                select(Wishlist)
                .options(
                    selectinload(Wishlist.wishlist_items).selectinload(WishlistItem.product)
                ).where(Wishlist.wishlist_id == check_wishlist_exists.wishlist_id)
            )
        run_query = await db.execute(query)
        got_data_query_from_data = run_query.scalars().first()


        return [
            {"wishlist_id" : got_data_query_from_data.wishlist_id,
            "user_id" : got_data_query_from_data.user_id,
            "created_at" : got_data_query_from_data.created_at,
            "wishlist_items" : [
                {
                    "wishlist_item_id" : items.wishlist_item_id,
                    "wishlist_id" : items.wishlist_id,
                    "product_id" : items.product_id,
                    "product" : [
                        {
                            "product_id": items.product.product_id,
                            "category_id": items.product.category_id,
                            "product_name": items.product.product_name,
                            "description": items.product.description
                        } 
                    ]
                } for items in got_data_query_from_data.wishlist_items
            ]} 
         ] 
    
    add_data_wishlist = Wishlist(
        user_id = check_data_user.user_id
    )
    db.add(add_data_wishlist)
    await db.commit()
    await db.refresh(add_data_wishlist)

    add_data_to_wishlist_item = WishlistItem(
        wishlist_id = add_data_wishlist.wishlist_id,
        product_id = request.product_id
    )

    db.add(add_data_to_wishlist_item)
    await db.commit()
    await db.refresh(add_data_to_wishlist_item)
    query = (
                select(Wishlist)
                .options(
                    selectinload(Wishlist.wishlist_items).selectinload(WishlistItem.product)
                ).where(Wishlist.wishlist_id == add_data_wishlist.wishlist_id)
            )
    run_query = await db.execute(query)
    got_data_query_from_data = run_query.scalars().first()


    return [
            {"wishlist_id" : got_data_query_from_data.wishlist_id,
            "user_id" : got_data_query_from_data.user_id,
            "created_at" : got_data_query_from_data.created_at,
            "wishlist_items" : [
                {
                    "wishlist_item_id" : items.wishlist_item_id,
                    "wishlist_id" : items.wishlist_id,
                    "product_id" : items.product_id,
                    "product" : [
                        {
                            "product_id": items.product.product_id,
                            "category_id": items.product.category_id,
                            "product_name": items.product.product_name,
                            "description": items.product.description
                        } 
                    ]
                } for items in got_data_query_from_data.wishlist_items
            ]} 
         ] 
     

@router.put('/{id}')
async def update_wishlist(id : int,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    delete_query = delete(WishlistItem).where(WishlistItem.product_id == id)
    await db.execute(delete_query)
    await db.commit()

    return {"detail" : "Product removed from wishlist"}

@router.get('')
async def get_all_wishlist(db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    check_user_data_query = await db.execute(select(User).where(User.email == current_user.email))
    check_data_user = check_user_data_query.scalars().first()

    query = (
                select(Wishlist)
                .options(
                    selectinload(Wishlist.wishlist_items).selectinload(WishlistItem.product)
                ).where(Wishlist.user_id == check_data_user.user_id)
            )
    run_query = await db.execute(query)
    got_data_query_from_data = run_query.scalars().first()


    return [
            {"wishlist_id" : got_data_query_from_data.wishlist_id,
            "user_id" : got_data_query_from_data.user_id,
            "created_at" : got_data_query_from_data.created_at,
            "wishlist_items" : [
                {
                    "wishlist_item_id" : items.wishlist_item_id,
                    "wishlist_id" : items.wishlist_id,
                    "product_id" : items.product_id,
                    "product" : [
                        {
                            "product_id": items.product.product_id,
                            "category_id": items.product.category_id,
                            "product_name": items.product.product_name,
                            "description": items.product.description
                        } 
                    ]
                } for items in got_data_query_from_data.wishlist_items
            ]} 
         ] 
    pass
