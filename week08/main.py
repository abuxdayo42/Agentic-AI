from agent import execute_tool, print_result


def procurement_agent(product_name, quantity, user_role="faculty"):

    print("\n--- STEP 1: SEARCH PRODUCT ---")

    search = execute_tool(
        "search_products",
        {"query": product_name},
        user_role,
    )
    print_result("search_products", search)

    if not search.get("success") or not search.get("results"):
        print("Product not found.")
        return

    product = search["results"][0]
    product_id = product["product_id"]

    print("\n--- STEP 2: CHECK INVENTORY ---")

    inventory = execute_tool(
        "check_inventory",
        {
            "product_id": product_id,
            "quantity": quantity,
        },
        user_role,
    )
    print_result("check_inventory", inventory)

    if not inventory.get("success"):
        print("Inventory check failed.")
        return

    if not inventory["sufficient"]:
        print("Insufficient stock. Request stopped.")
        return

    print("\n--- STEP 3: GET SUPPLIER QUOTE ---")

    quote = execute_tool(
        "get_supplier_quote",
        {
            "product_id": product_id,
            "quantity": quantity,
        },
        user_role,
    )
    print_result("get_supplier_quote", quote)

    if not quote.get("success"):
        print("Supplier quote unavailable.")
        return

    print("\n--- STEP 4: CALCULATE TOTAL ---")

    calculation = execute_tool(
        "calculate_total",
        {
            "unit_price": quote["unit_price"],
            "quantity": quantity,
        },
        user_role,
    )
    print_result("calculate_total", calculation)

    if not calculation.get("success"):
        print("Calculation failed.")
        return

    print("\n--- STEP 5: PREPARE PURCHASE REQUEST ---")

    # This is a simulated draft operation.
    request = execute_tool(
        "create_purchase_request",
        {
            "product_id": product_id,
            "quantity": quantity,
            "unit_price": quote["unit_price"],
            "supplier_id": quote["supplier_id"],
        },
        user_role,
    )
    print_result("create_purchase_request", request)

    print("\n--- WORKFLOW COMPLETED ---")


if __name__ == "__main__":

    product = input("Enter product: ")
    quantity = int(input("Enter quantity: "))

    procurement_agent(
        product_name=product,
        quantity=quantity,
        user_role="faculty",
    )
