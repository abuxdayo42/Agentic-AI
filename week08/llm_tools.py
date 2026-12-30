LLM_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": "Search the procurement product catalogue.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": "Check the available quantity of a product.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {"type": "string"},
                    "quantity": {"type": "integer"}
                },
                "required": ["product_id", "quantity"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_supplier_quote",
            "description": "Retrieve the supplier quotation for a product.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {"type": "string"},
                    "quantity": {"type": "integer"}
                },
                "required": ["product_id", "quantity"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_total",
            "description": "Calculate the total procurement cost.",
            "parameters": {
                "type": "object",
                "properties": {
                    "unit_price": {"type": "number"},
                    "quantity": {"type": "integer"}
                },
                "required": ["unit_price", "quantity"],
                "additionalProperties": False
            }
        }
    }
]
