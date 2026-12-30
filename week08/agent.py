import json

from tools import (
    search_products,
    check_inventory,
    get_supplier_quote,
    calculate_total,
    create_purchase_request,
)


TOOL_REGISTRY = {
    "search_products": {
        "function": search_products,
        "permission": "read",
    },
    "check_inventory": {
        "function": check_inventory,
        "permission": "read",
    },
    "get_supplier_quote": {
        "function": get_supplier_quote,
        "permission": "read",
    },
    "calculate_total": {
        "function": calculate_total,
        "permission": "compute",
    },
    "create_purchase_request": {
        "function": create_purchase_request,
        "permission": "write",
    },
}


def execute_tool(tool_name, arguments, user_role="faculty"):
    tool = TOOL_REGISTRY.get(tool_name)

    if tool is None:
        return {
            "success": False,
            "error": "UNKNOWN_TOOL",
        }

    permission = tool["permission"]

    if permission == "write" and user_role not in {
        "faculty",
        "procurement_officer",
    }:
        return {
            "success": False,
            "error": "UNAUTHORIZED",
        }

    try:
        result = tool["function"](**arguments)
        return result

    except (TypeError, ValueError) as exc:
        return {
            "success": False,
            "error": "INVALID_ARGUMENTS",
            "message": str(exc),
        }

    except Exception:
        return {
            "success": False,
            "error": "TOOL_EXECUTION_FAILED",
        }


def print_result(name, result):
    print(f"\nTool: {name}")
    print(json.dumps(result, indent=2))
