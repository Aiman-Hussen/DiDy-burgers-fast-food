class MenuItem:
    """This represents items in the menu."""

    def __init__(
        self,
        item_id: int,
        name: str,
        category: str,
        price: float,
        available: bool = True,
    ):
        self.item_id = item_id
        self.name = name
        self.category = category
        self.price = price
        self.available = available

    def update_price(self, new_price: float) -> None:
        """updates the items price."""
        if new_price <= 0:
            raise ValueError("it needs to be more than zero.")
        self.price = new_price

    def toggle_availability(self) -> None:
        """checks if the item is available."""
        self.available = not self.available

    def format_display(self) -> str:
        """just shows the menu."""
        status = "Available" if self.available else "Unavailable"
        return f"[{self.item_id}] {self.name} ({self.category}) - €{self.price:.2f} [{status}]"

    def to_dict(self) -> dict:
        """Makes it easier to save."""
        return {
            "item_id": self.item_id,
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "available": self.available,
        }
class Order:
    """shows a customer order in the fast-food system."""

    VALID_STATUSES = {"Open", "Preparing", "Completed", "Cancelled"}

    def __init__(self, order_id: int, customer_name: str = "Guest", status: str = "Open"):
        # Inicializes the order and an empty list for the items
        self.order_id = order_id
        self.customer_name = customer_name
        self.status = status if status in self.VALID_STATUSES else "Open"
        self.items: list[dict] = []

    def add_item(self, menu_item: MenuItem, quantity: int = 1) -> None:
        """Adds an available menu item to the order or increases its quantity."""
        # Validates if the changes are possible before any be made
        if not menu_item.available:
            raise ValueError(f"Item '{menu_item.name}' is currently unavailable.")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        # if the item is in the order it will add, but if not, it will just add a new one
        for entry in self.items:
            if entry["item"].item_id == menu_item.item_id:
                entry["quantity"] += quantity
                return

        self.items.append({"item": menu_item, "quantity": quantity})

    def remove_item(self, item_id: int) -> bool:
        """Removes an item from the order by item ID."""
        for index, entry in enumerate(self.items):
            if entry["item"].item_id == item_id:
                self.items.pop(index)
                return True
        return False

    def calculate_total(self) -> float:
        """Calculates the final total."""
        # rounds the total to 2 decimal places
        total = 0.0
        for entry in self.items:
            total += entry["item"].price * entry["quantity"]
        return round(total, 2)

    def update_status(self, new_status: str) -> None:
        """Updates the order status if valid."""
        if new_status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{new_status}'.")
        self.status = new_status

    def format_summary(self) -> str:
        """Returns a formatted text summary of the order."""
        lines = [
            f"Order #{self.order_id} | Customer: {self.customer_name} | Status: {self.status}"
        ]
        if not self.items:
            lines.append("  (No items in order)")
        else:
            for entry in self.items:
                item = entry["item"]
                qty = entry["quantity"]
                subtotal = item.price * qty
                lines.append(f"  - {qty}x {item.name} (${item.price:.2f} each) = ${subtotal:.2f}")
        lines.append(f"Total: ${self.calculate_total():.2f}")
        return "\n".join(lines)
class Customer:
    """Shows a costumer's details with Loyalty points and order history."""

    def __init__(self, customer_id: int, name: str, loyalty_points: int = 0):
        # Inicializa os dados do cliente e uma lista vazia para o histórico de pedidos
        self.customer_id = customer_id
        self.name = name
        self.loyalty_points = max(0, loyalty_points)
        self.order_history: list[int] = []

    def add_loyalty_points(self, amount_spent: float) -> int:
        """Adds 1 loyalty point for every 1 Euro spent ."""
        # the value is rounded to below
        if amount_spent < 0:
            raise ValueError("Amount spent cannot be negative.")
        earned = int(amount_spent)
        self.loyalty_points += earned
        return earned

    def redeem_points(self, points: int) -> float:
        """Redeems loyalty points for a discount (€0.10 per point) and returns discount value."""
        if points <= 0:
            raise ValueError("Points to redeem must be greater than zero.")
        if points > self.loyalty_points:
            raise ValueError("Insufficient loyalty points.")
        self.loyalty_points -= points
        return round(points * 0.10, 2)

    def record_order(self, order_id: int) -> None:
        """Saves the order ID in the customer's history."""
        # Prevents duplication too
        if order_id not in self.order_history:
            self.order_history.append(order_id)

    def format_profile(self) -> str:
        """Returns a formatted summary of the customer profile."""
        orders_count = len(self.order_history)
        return (
            f"Customer #{self.customer_id}: {self.name} | "
            f"Points: {self.loyalty_points} | Orders: {orders_count}"
        )    
    if __name__ == "__main__":
        burger = MenuItem(1, "Double Burger", "Burgers", 7.90)
        print(burger.format_display())