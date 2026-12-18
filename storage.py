import csv
from pathlib import Path
from models import MenuItem


def save_menu_to_csv(menu_items: list[MenuItem], file_path: str = "menu.csv") -> None:
    """Saves the menu into a CSV file."""
    path = Path(file_path)
    fieldnames = ["item_id", "name", "category", "price", "available"]

    with path.open(mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for item in menu_items:
            writer.writerow(item.to_dict())


def load_menu_from_csv(file_path: str = "menu.csv") -> list[MenuItem]:
    """Loads MenuItem elements and return as the menu."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Menu file not found: {file_path}")

    items: list[MenuItem] = []
    with path.open(mode="r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            item_id = int(row["item_id"])
            name = row["name"].strip()
            category = row["category"].strip()
            price = float(row["price"])
            available = row["available"].strip().lower() == "true"
            items.append(MenuItem(item_id, name, category, price, available))

    return items