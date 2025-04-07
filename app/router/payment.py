from fastapi.routing import APIRouter
from fastapi import Depends,HTTPException,status,Query
from fastapi.responses import StreamingResponse
from ..database.model import Payment
from ..database.schema import PaymentCreateSchema,PaymentUpdateSchema,PaymentResponseSchema,Login,TokenData
from sqlalchemy.ext.asyncio import AsyncSession
from ..database.database import get_DB
from ..authentication.authentication import get_current_user
from sqlalchemy.future import select
from sqlalchemy import delete,func
from typing import List,Optional
import matplotlib.pyplot as plt
import io
from PIL import Image
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from xhtml2pdf import pisa
from fastapi.responses import JSONResponse
import os
from pathlib import Path

router = APIRouter(
    prefix='/payment',
    tags=['payment']
)

@router.post('',response_model=PaymentResponseSchema)
async def create_payment(request : PaymentCreateSchema,db : AsyncSession =Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    added_data = Payment(
        order_id = request.order_id,
        user_id = request.user_id,
        amount = request.amount,
        payment_method = request.payment_method,
        payment_status = request.payment_status
    )
    db.add(added_data)
    await db.commit()
    await db.refresh(added_data)
    return added_data

@router.put('/{id}',response_model=PaymentResponseSchema)
async def update_payment(id: int ,request : PaymentUpdateSchema,db : AsyncSession =Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    execute_payment_data = await db.execute(select(Payment).where(Payment.payment_id == id))
    payment_data = execute_payment_data.scalars().first()

    if not payment_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='There is nothing to update')
    
    payment_data.payment_status = request.payment_status
    payment_data.payment_date = request.payment_date
    
    await db.commit()
    await db.refresh(payment_data)

    executed_query = await db.execute(select(Payment).where(Payment.payment_id == id))
    
    payment_updated_data = executed_query.scalars().first()

    return {
        "payment_id" : payment_updated_data.payment_id,
        "order_id" : payment_updated_data.order_id,
        "user_id" : payment_updated_data.user_id,
        "amount" : payment_updated_data.amount,
        "payment_method" : payment_updated_data.payment_method,
        "payment_date" : payment_updated_data.payment_date,
        "payment_status" : payment_updated_data.payment_status
    }

@router.get('',response_model=List[PaymentResponseSchema])
async def get_all_payment(db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    execute_payment_data = await db.execute(select(Payment))
    payment_data = execute_payment_data.scalars().all()

    return [{
        "payment_id" : paydata.payment_id,
        "order_id" : paydata.order_id,
        "user_id" : paydata.user_id,
        "amount" : paydata.amount,
        "payment_method" : paydata.payment_method,
        "payment_date" : paydata.payment_date,
        "payment_status" : paydata.payment_status
    } for paydata in payment_data]

@router.get('/onlypaid',response_model=List[PaymentResponseSchema])
async def get_only_paid_bills(payment_status: Optional[str] = Query(None, description="Filter by payment status"),db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    execute_payment_data = await db.execute(select(Payment).where(Payment.payment_status == payment_status))
    payment_data = execute_payment_data.scalars().all()
    if not payment_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='There is no payments for this Payment Status')

    return [{
        "payment_id" : paydata.payment_id,
        "order_id" : paydata.order_id,
        "user_id" : paydata.user_id,
        "amount" : paydata.amount,
        "payment_method" : paydata.payment_method,
        "payment_date" : paydata.payment_date,
        "payment_status" : paydata.payment_status
    } for paydata in payment_data]

@router.get('/{id}',response_model=List[PaymentResponseSchema])
async def get_only_bills(id : int,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
    execute_payment_data = await db.execute(select(Payment).where(Payment.payment_id == id))
    payment_data = execute_payment_data.scalars().all()
    if not payment_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='There is no payments')

    return [{
        "payment_id" : paydata.payment_id,
        "order_id" : paydata.order_id,
        "user_id" : paydata.user_id,
        "amount" : paydata.amount,
        "payment_method" : paydata.payment_method,
        "payment_date" : paydata.payment_date,
        "payment_status" : paydata.payment_status
    } for paydata in payment_data]


# @router.delete('/{id}',response_model=List[PaymentResponseSchema])
# async def get_only_paid_bills(id : int,db : AsyncSession = Depends(get_DB),current_user : TokenData = Depends(get_current_user)):
#     execute_payment_data =  delete(Payment).where(Payment.payment_id == id)
#     await db.commit()
#     await db.ex(execute_payment_data)

#     return {"detail" : "The Payment has been deleted"}

@router.get('/getgraph/finalgraph')
async def create_monthly_analysis_graph(db: AsyncSession = Depends(get_DB), current_user: TokenData = Depends(get_current_user)):
    # Fetch data
    query = (
        select(func.date_format(Payment.payment_date, '%b').label('month'),
               func.sum(Payment.amount).label('total_sales'),
               func.month(Payment.payment_date).label('month_number'))
        .where(Payment.payment_status == 'Paid')
        .group_by('month','month_number')
        .order_by('month_number') 
    )
    result = await db.execute(query)
    monthly_sales_data = result.fetchall()

    # Prepare data for the graph
    data_for_graph = [{"month": row[0], "total_sales": row[1]} for row in monthly_sales_data]
    months = [item["month"] for item in data_for_graph]
    total_sales = [item["total_sales"] for item in data_for_graph]

    # Generate Matplotlib graph as an image
    plt.figure(figsize=(10, 5))
    plt.plot(months, total_sales, marker='o', color='b')
    plt.xlabel("Month")
    plt.ylabel("Total Sales")
    plt.title("Monthly Sales Trend")
    plt.grid(True)
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    image_for_graph = Image.open(buf)

    # Set up PDF file path
    pdf_file_path = Path("output/monthly_sales_report.pdf")
    pdf_file_path.parent.mkdir(exist_ok=True, parents=True)
    
    # Generate the PDF using canvas
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)

    # Add logo
    logo_path = os.path.join(os.path.dirname(__file__), '../../logo/dd63bd72-bf4c-403f-93c7-eca11355bcdd.jpg')
    c.drawImage(logo_path, 1 * inch, 10 * inch, width=2 * inch, height=1 * inch)
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(3 * inch, 10.5 * inch, "Monthly Sales Report")

    # Add graph image to PDF
    c.drawImage(ImageReader(image_for_graph), 1 * inch, 6 * inch, width=5 * inch, height=3 * inch)

    # Add table
    c.setFont("Helvetica", 12)
    c.drawString(1 * inch, 5.5 * inch, "Sales Analysis")
    y = 5 * inch
    c.drawString(1 * inch, y, "Month")
    c.drawString(3 * inch, y, "Total Sales")
    y -= 0.3 * inch

    for item in data_for_graph:
        c.drawString(1 * inch, y, item["month"])
        c.drawString(3 * inch, y, f"${item['total_sales']}")
        y -= 0.3 * inch

    c.showPage()
    c.save()
    
    # Save buffer to PDF file
    with open(pdf_file_path, "wb") as f:
        f.write(buffer.getvalue())
    
    # Return link to PDF
    pdf_url = f"/static/{pdf_file_path.name}"
    return JSONResponse(content={"pdf_url": pdf_url})