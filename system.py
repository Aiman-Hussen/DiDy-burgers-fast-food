from models import Customer, MenuItem, Order


class FastFoodSystem:
    """Manages menu items, customers, and orders."""

    def __init__(self, restaurant_name: str = "DiDyCamel Fast Food"):
        # shows the name and the list in memorie
        self.restaurant_name = restaurant_name
        self.menu: dict[int, MenuItem] = {}
        self.customers: dict[int, Customer] = {}
        self.orders: list[Order] = []
        self._next_order_id = 1

    def add_menu_item(self, item: MenuItem) -> None:
        """Adds a MenuItem to the restaurant menu."""
        # Makes impossible to add 2 or more ites with same ID
        if item.item_id in self.menu:
            raise ValueError(f"Menu item ID {item.item_id} already exists.")
        self.menu[item.item_id] = item

    def register_customer(self, customer: Customer) -> None:
        """Adds a new customer in the system."""
        # Makes impossible to add 2 or more clients with same ID
        if customer.customer_id in self.customers:
            raise ValueError(f"Customer ID {customer.customer_id} already exists.")
        self.customers[customer.customer_id] = customer

    def create_order(self, customer_id: int) -> Order:
        """Creates a order for the client and saves it."""
        # looks for the client ID and creates a new order by incremental numbers
        if customer_id not in self.customers:
            raise ValueError(f"Customer ID {customer_id} not found.")
        customer = self.customers[customer_id]
        order = Order(order_id=self._next_order_id, customer_name=customer.name)
        self._next_order_id += 1
        self.orders.append(order)
        customer.record_order(order.order_id)
        return order

    def checkout_order(self, order_id: int, points_to_redeem: int = 0) -> float:
        """Finishes the order, applies and gives loyalty discount points"""
        target_order = None
        for order in self.orders:
            if order.order_id == order_id:
                target_order = order
                break

        if target_order is None:
            raise ValueError(f"Order #{order_id} not found.")

        total = target_order.calculate_total()
        customer = self._find_customer_by_name(target_order.customer_name)

        discount = 0.0
        if points_to_redeem > 0:
            if customer is None:
                raise ValueError("Cannot redeem points for an unregistered customer.")
            discount = customer.redeem_points(points_to_redeem)

        final_total = max(0.0, round(total - discount, 2))
        target_order.update_status("Completed")

        if customer is not None:
            customer.add_loyalty_points(final_total)

        return final_total

    def get_menu_display(self) -> str:
        """Returns a view of all menu items and checks if menu is empty."""
        if not self.menu:
            return "Menu is empty."
        return "\n".join(item.format_display() for item in self.menu.values())

    def _find_customer_by_name(self, name: str) -> Customer | None:
        """Easier way to find a customer by name."""
        for customer in self.customers.values():
            if customer.name == name:
                return customer
        return None