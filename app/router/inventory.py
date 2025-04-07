from fastapi import FastAPI,Depends,HTTPException,status
from fastapi.routing import APIRouter
from ..database.model import Inventory
from sqlalchemy.future import select
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession
from ..database.database import get_DB
from ..authentication.authentication import get_current_user
from sqlalchemy.orm import Session,selectinload
from typing import List
from ..database.schema import InventoryCreateSchema,InventoryResponseSchema,InventoryUpdateSchema,Login,UserUpdate,TokenData


router = APIRouter(
    prefix="/inventory",
    tags=['inventory']
)

@router.post('',response_model=InventoryResponseSchema)
async def create_inventory(request : InventoryCreateSchema,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):

    data_to_model_exists = await db.execute(select(Inventory).where(Inventory.product_id == request.product_id))
    Inventory_updated_data = data_to_model_exists.scalars().first()

    if Inventory_updated_data:
        Inventory_updated_data.quantity_in_stock = Inventory_updated_data.quantity_in_stock + request.quantity_in_stock
        await db.commit()
        await db.refresh(Inventory_updated_data)
        return Inventory_updated_data

    data_to_model = Inventory(
        product_id =  request.product_id,
        quantity_in_stock = request.quantity_in_stock
        )
    db.add(data_to_model)
    await db.commit()
    await db.refresh(data_to_model)

    return data_to_model

    
@router.put('/{id}',response_model=InventoryResponseSchema)
async def update_inventory(id : int,request : InventoryCreateSchema,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    # data_to_model = select(Inventory).options(selectinload(Inventory)).where(Inventory.inventory_id == id)
    data_to_model = await db.execute(select(Inventory).where(Inventory.inventory_id == id))
    Inventory_updated_data = data_to_model.scalars().first()

    if not Inventory_updated_data:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Inventory with ID {id} not found"
            )

    Inventory_updated_data.product_id = request.product_id
    Inventory_updated_data.quantity_in_stock = request.quantity_in_stock

    db.commit()
    db.refresh(Inventory_updated_data)
    print(data_to_model)
    return Inventory_updated_data

@router.get('',response_model=List[InventoryResponseSchema])
async def get_all_inventory(db : AsyncSession =Depends(get_DB),current_user : TokenData = Depends(get_current_user)):

    get_inventory_data = await db.execute(select(Inventory))
    final_data = get_inventory_data.scalars().all()

    return final_data

@router.get('/{id}',response_model=InventoryResponseSchema)
async def get_a_particular_inventory(id: int ,db : AsyncSession =Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    
    get_inventory_data = await db.execute(select(Inventory).where(Inventory.inventory_id == id))
    final_data = get_inventory_data.scalars().first()

    return final_data

@router.delete('/{id}')
async def delete_inventory(id :int ,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    delete_inventory = delete(Inventory).where(Inventory.inventory_id == id)
    await db.execute(delete_inventory)
    await db.commit()

    return {"detail" : "Product has been deleted successfully"}
