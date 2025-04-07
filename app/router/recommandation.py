from fastapi import FastAPI,HTTPException,status, Depends
from fastapi.routing import APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select,delete
from typing import List,Optional
from ..database.database import get_DB
import json
from ..database.model import Product, ProductImage,ProductAttribute,Category,Order,OrderItem,UserView,User
from ..database.schema import RecommendationRequest,Login,TokenData
from ..authentication.authentication import get_current_user_optional
from sqlalchemy.orm import selectinload
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict
from datetime import datetime,timedelta
from sqlalchemy import and_


router = APIRouter(
    prefix='/recommendation',
    tags=['recommendation']
)

@router.post('')
async def get_recommendation_based_on_orders(request: RecommendationRequest,db :AsyncSession = Depends(get_DB),current_user : Optional[TokenData] = Depends(get_current_user_optional)):
    product_id = request.product_id

    user_id_array = []
    product_id_array = []
    frequency_array = []


    query = select(Order).options(selectinload(Order.order_items))
    run_query = await db.execute(query)

    query_data = run_query.scalars().all()

    for order in query_data:
        for item in order.order_items:
            user_id_array.append(order.user_id)
            product_id_array.append(item.product_id)
            print(item)
    
    transactions = pd.DataFrame({
    "user_id": user_id_array,
    "product_id": product_id_array
    })

    frequency_data = transactions.groupby(['user_id','product_id']).size().reset_index(name='frequency')

    frequency_array.append(frequency_data)


    final_user_id_array = []
    final_product_id_array = []
    final_frequency_array = []

    for _,row in frequency_data.iterrows():
        final_user_id_array.append(int(row['user_id']))
        final_product_id_array.append(int(row['product_id']))
        final_frequency_array.append(int(row['frequency']))
    print("uyuy",final_frequency_array)
    print("trtr",final_product_id_array)
    print("wewe",final_user_id_array)

    data = pd.DataFrame({
    "user_id": final_user_id_array,
    "product_id": final_product_id_array,
    "rating": final_frequency_array  # You can use binary data (1/0) for clicks or views as well
    })
    user_item_matrix = data.pivot_table(index='user_id', columns='product_id', values='rating').fillna(0)
    product_similarity = cosine_similarity(user_item_matrix.T)

    similarity_df = pd.DataFrame(product_similarity, index=user_item_matrix.columns, columns=user_item_matrix.columns)

    if product_id not in similarity_df.index:
            raise HTTPException(status_code=404, detail="Product not found")
    similar_scores = similarity_df[product_id].sort_values(ascending=False)
    similar_products = similar_scores.head(5).index.tolist()
    return {"recommended_product_ids": similar_products}


@router.get('/based/on/afterandbeforeorder')
async def based_on_user_views(db: AsyncSession = Depends(get_DB), current_user: Optional[TokenData] = Depends(get_current_user_optional)):
    query_email = await db.execute(select(User).where(User.email == current_user.user.email))
    user = query_email.scalars().first()
    
    if not user:
        return {"message": "User not found"}
    
    today = datetime.utcnow()
    one_week_ago = today - timedelta(days=7)
    three_days_ago = today - timedelta(days=3)

    # Get recent views
    query_views = select(UserView).where(
        and_(
            UserView.user_id == user.user_id,
            UserView.view_timestamp >= one_week_ago
        )
    )
    result_views = await db.execute(query_views)
    recent_views = result_views.scalars().all()

    viewed_product_ids = [view.product_id for view in recent_views]

    # Get recent orders
    query_recent_orders = (
        select(Order)
        .options(selectinload(Order.order_items))
        .where(
            and_(
                Order.user_id == user.user_id,
                Order.order_date >= three_days_ago,
                OrderItem.product_id.in_(viewed_product_ids)
            )
        )
    )
    result_orders = await db.execute(query_recent_orders)
    recent_orders = result_orders.scalars().all()

    ordered_product_ids = {item.product_id for order in recent_orders for item in order.order_items}
    not_ordered_product_ids = set(viewed_product_ids) - ordered_product_ids

    recommendations_not_ordered = []
    recommendations_related = []

    if not_ordered_product_ids:
        # First get products with their images
        query_products = (
            select(Product)
            .options(selectinload(Product.images))
            .where(Product.product_id.in_(not_ordered_product_ids))
        )
        result_products = await db.execute(query_products)
        products = result_products.scalars().all()
        
        # Get category IDs from these products
        category_ids = [product.category_id for product in products]

        if category_ids:
            # Get similar products with their images
            query_similar = (
                select(Product)
                .options(selectinload(Product.images))
                .where(Product.category_id.in_(category_ids))
            )
            result_similar = await db.execute(query_similar)
            similar_products = result_similar.scalars().all()
            recommendations_not_ordered.extend(similar_products)

    if ordered_product_ids:
        # Get products with their images first
        query_ordered_products = (
            select(Product)
            .options(selectinload(Product.images))
            .where(Product.product_id.in_(ordered_product_ids))
        )
        result_ordered_products = await db.execute(query_ordered_products)
        ordered_products = result_ordered_products.scalars().all()
        
        # Get category IDs from these products
        category_ids = {product.category_id for product in ordered_products}
        
        if category_ids:
            query_related = (
                select(Product)
                .options(selectinload(Product.images))
                .where(
                    Product.category_id.in_(category_ids),
                    ~Product.product_id.in_(ordered_product_ids)
                )
            )
            result_related = await db.execute(query_related)
            related_products = result_related.scalars().all()
            recommendations_related.extend(related_products)

    # Remove duplicates while preserving order
    seen = set()
    recommendations_not_ordered = [
        product for product in recommendations_not_ordered 
        if product.product_id not in seen and not seen.add(product.product_id)
    ]
    
    seen = set()
    recommendations_related = [
        product for product in recommendations_related 
        if product.product_id not in seen and not seen.add(product.product_id)
    ]

    response = {
        "not_ordered_recommendations": recommendations_not_ordered,
        "related_recommendations": recommendations_related
    }
    return response

@router.get('/youmayalsolike')
async def you_may_also_like(db: AsyncSession = Depends(get_DB), current_user: Optional[TokenData] = Depends(get_current_user_optional)):
    query_email = await db.execute(select(User).where(User.email == current_user.email))
    user = query_email.scalars().first()
    if not user:
        return {"message": "User not found"}
    query_views = select(UserView).where(UserView.user_id == user.user_id)
    result_views = await db.execute(query_views)
    user_views = result_views.scalars().all()

    viewed_product_ids = {view.product_id for view in user_views}

    query_similar_users = (
        select(UserView.user_id, UserView.product_id)
        .where(UserView.product_id.in_(viewed_product_ids))
        .group_by(UserView.user_id, UserView.product_id)
    )

    result_similar_users = await db.execute(query_similar_users)
    similar_user_views = result_similar_users.fetchall()

    recommended_products = set()

    for user_id, product_id in similar_user_views:
        if user_id != user.user_id:  
            query_other_products = select(UserView.product_id).where(UserView.user_id == user_id)
            result_other_products = await db.execute(query_other_products)
            ids_ids = result_other_products.scalars().all()
            print("yuyu",ids_ids)
            other_product_ids = {view for view in ids_ids}
            print("yuyu",other_product_ids)
            recommended_products.update(other_product_ids - viewed_product_ids)

            
    if recommended_products:
        query_recommended_products = select(Product).where(Product.product_id.in_(recommended_products)).options(selectinload(Product.images))
        result_recommended_products = await db.execute(query_recommended_products)
        recommended_products_details = result_recommended_products.scalars().all()

        return {"you_may_also_like": recommended_products_details}
    else:
        return {"message": "No recommendations found."}
    

@router.get('/productYouAreSeeing/{id}')
async def basedOnYouAreSeeing(id: int,db : AsyncSession =Depends(get_DB),current_user : Optional[TokenData] = Depends(get_current_user_optional)):
    print("🚀 ~ id:000000000000000000000000000000000000000000000", id)
    
    query_which_product = await db.execute(select(Product).where(Product.product_id == id))
    after_running_query = query_which_product.scalars().first()
    print("🚀 ~ after_running_query:", after_running_query)

    print("🚀 ~  after_running_query.category_id:",  after_running_query.category_id)
    query_for_related_product_which_user_seeing = await db.execute(select(Product).options(selectinload(Product.images)).where(Product.category_id == after_running_query.category_id))
    after_executing_this_query = query_for_related_product_which_user_seeing.scalars().all()
    print("🚀 ~ after_executing_this_query:", after_executing_this_query)
    return [ {
            "product_id": data.product_id,
            "category_id": data.category_id,
            "brand_id" : data.brand_id,
            "product_name": data.product_name,
            "description": data.description,
            "price": float(data.price),  
            "stock": data.stock,
            "status": data.status,
            "created_at": data.created_at,
            "updated_at": data.updated_at,
            "images": [
                {
                    "image_id": img.product_image_id,
                    "product_id": img.product_id,
                    "image_url": img.image_url,
                    "alt_text": img.alt_text,
                    "created_at": img.created_at
                } for img in (data.images or [])
            ],
     }for data in after_executing_this_query ]
    

    

@router.get('/thedatayouwannaget')
async def thedatayouwannaget(db: AsyncSession = Depends(get_DB), current_user: Optional[TokenData] = Depends(get_current_user_optional)):
    query_for_user = await db.execute(select(User).where(User.email == current_user.email))
    got_data = query_for_user.scalars().first()

    if not got_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='You are not registered')
    
    query_the_last_product = await db.execute(select(UserView).where(UserView.user_id == got_data.user_id).order_by(UserView.view_timestamp.desc()).limit(1))
    got_last_product_data = query_the_last_product.scalars().first()

    if got_last_product_data is None:
        raise HTTPException(status_code=404, detail="Product not found")

    query_know_product = await db.execute(select(Product.category_id).where(Product.product_id == got_last_product_data.product_id))
    known_product = query_know_product.scalars().first()

    query_for_all_products = await db.execute(select(Product).options(selectinload(Product.images)).where(Product.category_id == known_product))
    all_products = query_for_all_products.scalars().all()

    return [all_products]


