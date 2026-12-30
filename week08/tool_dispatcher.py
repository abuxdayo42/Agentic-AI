def check_inventory(product, quantity):
    return {
        "product": product,
        "requested": quantity,
        "available": 12
    }


def get_supplier_quote(product, quantity):
    return {
        "product": product,
        "quantity": quantity,
        "unit_price": 150000
    }


TOOLS = {
    "check_inventory": check_inventory,
    "get_supplier_quote": get_supplier_quote
}

tool_name = "check_inventory"

tool_function = TOOLS.get(tool_name)

if tool_function is None:
    raise ValueError("Unknown tool")

result = tool_function(
    product="laptop",
    quantity=10
)

print(result)
