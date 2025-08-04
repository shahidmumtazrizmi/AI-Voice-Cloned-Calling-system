from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
from models import CustomerCreate, CustomerUpdate, Customer
from utils.firebase import FirebaseManager
from utils.validation import ValidationManager

router = APIRouter()

@router.post("/", response_model=Customer, status_code=201)
async def create_customer(customer: CustomerCreate):
    """Create a new customer"""
    # Validate phone number
    if not ValidationManager.validate_phone_number(customer.phone_number):
        raise HTTPException(status_code=400, detail="Invalid phone number")

    # Sanitize input
    customer_dict = customer.model_dump()
    for key in customer_dict:
        if isinstance(customer_dict[key], str):
            customer_dict[key] = ValidationManager.sanitize_input(customer_dict[key])

    try:
        customer_id = await FirebaseManager.create_customer(customer_dict)
        created_customer = await FirebaseManager.get_customer(customer_id)
        if not created_customer:
            raise HTTPException(status_code=500, detail="Failed to create customer")
        return Customer(**created_customer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{customer_id}", response_model=Customer)
async def get_customer(customer_id: str):
    """Get customer by ID"""
    customer = await FirebaseManager.get_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return Customer(**customer)

@router.get("/", response_model=List[Customer])
async def list_customers(
    limit: int = Query(default=100, le=100),
    offset: int = Query(default=0, ge=0),
    search: Optional[str] = None
):
    """List customers with optional search and pagination"""
    try:
        customers = await FirebaseManager.list_customers(limit=limit, offset=offset)
        if search:
            search = search.lower()
            customers = [
                customer for customer in customers
                if search in customer['name'].lower() or
                search in customer['phone_number'] or
                (customer.get('email') and search in customer['email'].lower())
            ]
        return [Customer(**customer) for customer in customers]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{customer_id}", response_model=Customer)
async def update_customer(customer_id: str, customer: CustomerUpdate):
    """Update customer information"""
    # Validate existing customer
    existing_customer = await FirebaseManager.get_customer(customer_id)
    if not existing_customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Validate phone number if provided
    if customer.phone_number and not ValidationManager.validate_phone_number(customer.phone_number):
        raise HTTPException(status_code=400, detail="Invalid phone number")

    # Sanitize input
    update_data = customer.model_dump(exclude_unset=True)
    for key in update_data:
        if isinstance(update_data[key], str):
            update_data[key] = ValidationManager.sanitize_input(update_data[key])

    try:
        success = await FirebaseManager.update_customer(customer_id, update_data)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update customer")
        
        updated_customer = await FirebaseManager.get_customer(customer_id)
        return Customer(**updated_customer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{customer_id}", status_code=204)
async def delete_customer(customer_id: str):
    """Soft delete a customer"""
    success = await FirebaseManager.delete_customer(customer_id)
    if not success:
        raise HTTPException(status_code=404, detail="Customer not found")
    return None