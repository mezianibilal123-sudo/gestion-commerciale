# Gestion Commerciale

Desktop application for managing a small business, built with Python and `customtkinter`.

## Features

- Manage categories and products
- Manage stock and stock movements
- Manage clients
- Create and track orders
- Generate invoices
- Track sales

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python |
| Interface | customtkinter |
| Database | MySQL |
| Local server | XAMPP |

## Project Status

✅ Completed. Categories, products, stock, clients, orders, invoices, and sales tracking are all implemented.

## How to run

1. Install [Python](https://www.python.org) and [XAMPP](https://www.apachefriends.org).
2. Start **Apache** and **MySQL** from XAMPP.
3. Clone the project:

```bash
git clone https://github.com/mezianibilal123-sudo/gestion-commerciale.git
```

4. Install the required packages:

```
pip install customtkinter mysql-connector-python
```

5. Open `http://localhost/phpmyadmin` and create an empty database named `gestion_stock`. The tables are created automatically when the app runs.
6. Run the app:

```
python main.py
```
