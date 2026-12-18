from models import Customer, MenuItem, Order
from storage import load_menu_from_csv, save_menu_to_csv
from system import FastFoodSystem


def seed_initial_data(system: FastFoodSystem) -> None:
    """Populates initial menu items and sample customers for testing."""
    # Carrega o cardápio do CSV se existir; caso contrário, cria itens padrão e salva
    try:
        loaded_items = load_menu_from_csv("menu.csv")
        for item in loaded_items:
            system.add_menu_item(item)
    except FileNotFoundError:
        default_items = [
            MenuItem(1, "Classic Burger", "Burgers", 5.90),
            MenuItem(2, "Double Cheese Burger", "Burgers", 7.90),
            MenuItem(3, "Crispy Fries", "Sides", 3.20),
            MenuItem(4, "Cola Zero", "Drinks", 2.10),
        ]
        for item in default_items:
            system.add_menu_item(item)
        save_menu_to_csv(list(system.menu.values()), "menu.csv")

    # Pre made costumers just to test
    initial_customers = [
        Customer(1, "Aiman", loyalty_points=10),
        Customer(2, "Maria", loyalty_points=25),
        Customer(3, "Lucas", loyalty_points=0),
    ]
    for customer in initial_customers:
        if customer.customer_id not in system.customers:
            system.register_customer(customer)


def select_or_register_customer(system: FastFoodSystem) -> Customer | None:
    """Allows selecting an existing customer by ID, registering a new one, or continuing as guest."""
    print("\nRegistered customers:")
    for cust in system.customers.values():
        print(f"  ID {cust.customer_id}: {cust.name} ({cust.loyalty_points} pts)")
    print("  ID 0: Guest checkout (no loyalty points or history)")

    raw_id = input("Enter your Customer ID (or 0 for guest): ").strip()
    if raw_id == "" or raw_id == "0":
        return None

    customer_id = int(raw_id)
    if customer_id < 0:
        raise ValueError("Customer ID cannot be negative.")

    if customer_id in system.customers:
        return system.customers[customer_id]

    # If the ID doesn't match with any client, it will give option to create a new one
    register_choice = input(f"Customer ID {customer_id} not found. Register new customer? (y/n): ").strip().lower()
    if register_choice == "y":
        name = input("Enter customer name: ").strip()
        if not name:
            raise ValueError("Customer name cannot be empty.")
        new_customer = Customer(customer_id=customer_id, name=name, loyalty_points=0)
        system.register_customer(new_customer)
        print(f"Registered new customer: {new_customer.name} (ID {new_customer.customer_id}).")
        return new_customer

    return None


def print_menu_options() -> None:
    """Displays the main CLI options."""
    print("\n=== FAST FOOD SYSTEM MENU ===")
    print("1. View restaurant menu")
    print("2. Create and checkout an order")
    print("3. View customer profile & order history")
    print("4. Save menu to CSV")
    print("0. Exit")


def run_cli() -> None:
    """Runs the interactive command-line loop with error handling."""
    system = FastFoodSystem("QuickBite Fast Food")
    seed_initial_data(system)

    # choose wich costumer you buy as
    active_customer: Customer | None = None
    while True:
        try:
            active_customer = select_or_register_customer(system)
            break
        except ValueError as exc:
            print(f"\nInput error: {exc}. Try again.")

    while True:
        current_label = (
            f"{active_customer.name} (ID {active_customer.customer_id})"
            if active_customer is not None
            else "Guest (No Loyalty)"
        )
        print(f"\nActive user: {current_label}")
        print_menu_options()
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                print("\n--- MENU ---")
                print(system.get_menu_display())

            elif choice == "2":
                # Gives options of different costumers and guests (guests don't have loyalty points)
                switch = input(
                    f"Use current user [{current_label}]? (Enter = yes, 'c' = change/enter ID or guest): "
                ).strip().lower()
                if switch == "c":
                    active_customer = select_or_register_customer(system)

                if active_customer is not None:
                    order = system.create_order(customer_id=active_customer.customer_id)
                else:
                    order = Order(order_id=system._next_order_id, customer_name="Guest")
                    system._next_order_id += 1
                    system.orders.append(order)

                print(f"\nCreated Order #{order.order_id} for {order.customer_name}.")

                # allows to remove items before the check-out
                while True:
                    print("\n--- MENU ---")
                    print(system.get_menu_display())
                    print("\nCommands: [Item ID] to add | [R] to remove an item | [0] to finish and checkout")

                    action = input("Enter item ID, 'R' to remove, or '0' to finish: ").strip()

                    if action == "0":
                        break

                    if action.lower() == "r":
                        if not order.items:
                            print("\nCurrent order has no items to remove.")
                            continue

                        print("\nCurrent items in order:")
                        for entry in order.items:
                            item = entry["item"]
                            qty = entry["quantity"]
                            print(f"  [{item.item_id}] {qty}x {item.name}")

                        remove_id = int(input("Enter item ID to remove from order: "))
                        removed = order.remove_item(remove_id)
                        if removed:
                            print(f"Item ID {remove_id} removed from Order #{order.order_id}.")
                        else:
                            print(f"Item ID {remove_id} was not found in Order #{order.order_id}.")
                        continue

                    item_id = int(action)
                    if item_id not in system.menu:
                        raise ValueError(f"Item ID {item_id} does not exist.")

                    quantity = int(input("Enter quantity: "))
                    order.add_item(system.menu[item_id], quantity)
                    print(f"Added {quantity}x {system.menu[item_id].name} to Order #{order.order_id}.")

                if not order.items:
                    print("\nOrder has no items. Cancelling checkout.")
                else:
                    subtotal = order.calculate_total()
                    print(f"\nOrder Subtotal: €{subtotal:.2f}")

                    if active_customer is not None:
                        print(f"Available loyalty points: {active_customer.loyalty_points} (€0.10 discount per point)")
                        points_to_redeem = int(input("Enter points to redeem (or 0 for none): "))

                        final_amount = system.checkout_order(
                            order.order_id,
                            points_to_redeem=points_to_redeem,
                        )
                        discount = round(subtotal - final_amount, 2)
                        earned_points = int(final_amount)

                        print("\n" + order.format_summary())
                        print(f"Subtotal:          €{subtotal:.2f}")
                        print(f"Points redeemed:   {points_to_redeem} pts (-€{discount:.2f})")
                        print(f"Final paid amount: €{final_amount:.2f}")
                        print(f"Points earned:     +{earned_points} pts (New balance: {active_customer.loyalty_points} pts)")
                    else:
                        final_amount = subtotal
                        order.update_status("Completed")
                        print("\n" + order.format_summary())
                        print(f"Subtotal:          €{subtotal:.2f}")
                        print(f"Final paid amount: €{final_amount:.2f} (Guest order - no points applied)")

            elif choice == "3":
                cust_id_input = input("Enter Customer ID to view profile (or Enter for current): ").strip()
                if cust_id_input == "":
                    target_customer = active_customer
                else:
                    cust_id = int(cust_id_input)
                    if cust_id not in system.customers:
                        raise ValueError(f"Customer ID {cust_id} not found.")
                    target_customer = system.customers[cust_id]

                if target_customer is None:
                    print("\nNo active registered customer selected (currently in Guest mode).")
                else:
                    print(f"\n{target_customer.format_profile()}")
                    print(f"Order IDs history: {target_customer.order_history}")

            elif choice == "4":
                save_menu_to_csv(list(system.menu.values()), "menu.csv")
                print("\nMenu saved to menu.csv successfully.")

            elif choice == "0":
                print("\nExiting Fast Food System. See you next time!")
                break

            else:
                print("\nInvalid option. Please choose from the menu.")

        except ValueError as exc:
            print(f"\nInput/Business error: {exc}")
        except KeyError as exc:
            print(f"\nMissing record error: {exc}")
        except OSError as exc:
            print(f"\nFile error: {exc}")


if __name__ == "__main__":
    run_cli()