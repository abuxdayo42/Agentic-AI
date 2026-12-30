from schemas import (
    ProductSearchInput,
    InventoryInput,
    SupplierQuoteInput,
    CalculateTotalInput,
    PurchaseRequestInput,
)


# Simulated procurement database

PRODUCTS = [
    {
        "product_id": "P001",
        "name": "Laptop",
        "category": "Computers",
        "available": 15,
    },
    {
        "product_id": "P002",
        "name": "Office Chair",
        "category": "Furniture",
        "available": 30,
    },
    {
        "product_id": "P003",
        "name": "Office Desk",
        "category": "Furniture",
        "available": 8,
    },
]

SUPPLIERS = {
    "P001": {
        "supplier_id": "S001",
        "supplier_name": "Tech Supplier",
        "unit_price": 150000,
    },
    "P002": {
        "supplier_id": "S002",
        "supplier_name": "Office Supplier",
        "unit_price": 25000,
    },
    "P003": {
        "supplier_id": "S003",
        "supplier_name": "Furniture Supplier",
        "unit_price": 45000,
    },
}


# Tool 1: Search products (READ)

def search_products(query: str):
    data = ProductSearchInput(query=query)

    results = [
        product
        for product in PRODUCTS
        if data.query.lower() in product["name"].lower()
    ]

    return {
        "success": True,
        "results": results,
    }


# Tool 2: Check inventory (READ)

def check_inventory(product_id: str, quantity: int):
    data = InventoryInput(
        product_id=product_id,
        quantity=quantity,
    )

    product = next(
        (p for p in PRODUCTS if p["product_id"] == data.product_id),
        None,
    )

    if product is None:
        return {
            "success": False,
            "error": {
                "code": "PRODUCT_NOT_FOUND",
                "message": "Product does not exist.",
            },
        }

    available = product["available"]

    return {
        "success": True,
        "product_id": data.product_id,
        "requested": data.quantity,
        "available": available,
        "sufficient": available >= data.quantity,
    }


# Tool 3: Get supplier quote (READ)

def get_supplier_quote(product_id: str, quantity: int):
    data = SupplierQuoteInput(
        product_id=product_id,
        quantity=quantity,
    )

    supplier = SUPPLIERS.get(data.product_id)

    if supplier is None:
        return {
            "success": False,
            "error": {
                "code": "QUOTE_NOT_FOUND",
                "message": "No supplier quote is available.",
            },
        }

    return {
        "success": True,
        **supplier,
        "quantity": data.quantity,
    }


# Tool 4: Calculate total (COMPUTATION)

def calculate_total(unit_price: float, quantity: int):
    data = CalculateTotalInput(
        unit_price=unit_price,
        quantity=quantity,
    )

    total = data.unit_price * data.quantity

    return {
        "success": True,
        "unit_price": data.unit_price,
        "quantity": data.quantity,
        "total": total,
    }


# Tool 5: Create purchase request (WRITE)

def create_purchase_request(
    product_id: str,
    quantity: int,
    unit_price: float,
    supplier_id: str,
):
    data = PurchaseRequestInput(
        product_id=product_id,
        quantity=quantity,
        unit_price=unit_price,
        supplier_id=supplier_id,
    )

    product = next(
        (p for p in PRODUCTS if p["product_id"] == data.product_id),
        None,
    )

    if product is None:
        return {
            "success": False,
            "error": {
                "code": "PRODUCT_NOT_FOUND",
                "message": "Product does not exist.",
            },
        }

    if data.quantity > product["available"]:
        return {
            "success": False,
            "error": {
                "code": "INSUFFICIENT_STOCK",
                "message": "Requested quantity exceeds available stock.",
            },
        }

    # Teaching simulation: create a draft only.
    # No supplier order is submitted and stock is not deducted.

    return {
        "success": True,
        "status": "DRAFT",
        "request_id": "PR-2026-001",
        "product_id": data.product_id,
        "quantity": data.quantity,
        "unit_price": data.unit_price,
        "supplier_id": data.supplier_id,
        "total": data.quantity * data.unit_price,
        "message": "Purchase request draft created.",
    }
