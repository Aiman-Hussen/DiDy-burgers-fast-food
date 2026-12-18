&#x20;***Fast Food System***



&#x20;  A modular command-line management system written in Python for handling fast-food restaurant operations, including menu management, customer loyalty points, order creation and checkout, and CSV file persistence.





&#x20;***Key Features***

&#x20;  View the range of food and drink available with the item ID, category, price and availability status in the MenuItem.

Create custom orders, add and remove items from the order, earn loyalty points, all automatically calculated.

Choose between different costumers ,create new ones or even buy as a guest and check the costumer profile.

Automatically creates a local menu.csv and a strong error handler, invalidating most missing values.



&#x20;

&#x20;***Project Structure***



\- **models.py**  — Defines the main classes: **MenuItem**, **Order**, **Customer** and **LoyaltySystem**

\- **system.py**  — The brain of **DiDyCamel FastFood**, managing menu items, customers and orders.

\- **storage.py** — Takes care of reading and writing for **menu.csv** (**load\_menu\_from\_csv and save\_menu\_to\_csv**).

\- **main.py**    — Main door for the restaurant, here you find the interactive menu, initial data seeding and error management.

\- **menu.csv**   — Auto-generated **CSV file** that stores the restaurant menu.







&#x20;**Installation \& Execution**



&#x20;**Prerequisites**

\- **Python** 3.10 or higher. Only Python standard library modules used: **csv** and **pathlib**.



**Running the Application**

&#x20;Clone or download this repository and open a terminal in the project folder:

```bash

cd fastfood\\\\\\\_system

python main.py



