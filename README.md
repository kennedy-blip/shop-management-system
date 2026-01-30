# QuickShop Pro

A lightweight, web-based Shop Management System built with Python (FastAPI) and Vanilla JavaScript. Designed to help small shop owners manage inventory, process sales, and track basic analytics without the overhead of complex enterprise software.

![QuickShop Pro Screenshot](https://via.placeholder.com/800x400?text=QuickShop+Pro+Screenshot)

## Features

-   **Dashboard**: Visualize daily sales, total orders, and low stock alerts.
-   **Point of Sale (POS)**: Intuitive grid layout for quick sales processing with real-time stock checks.
-   **Inventory Management**: Add, edit, and delete products. Automatic low-stock detection.
-   **Sales History**: View recent transactions and totals.
-   **Responsive Design**: Works on tablets and desktops (optimal for shop counters).
-   **Zero Config Database**: Uses TinyDB (JSON file) for easy setup—no SQL server required.

## Tech Stack

-   **Backend**: Python, FastAPI, TinyDB
-   **Frontend**: HTML5, Tailwind CSS (via CDN), Vanilla JavaScript
-   **Icons**: FontAwesome (via CDN)

## Installation

1.  **Prerequisites**: Ensure you have Python 3.7+ installed.

2.  **Clone or Download**: Get the files `index.html` and `main.py` in the same directory.

3.  **Install Dependencies**:
    ```bash
    pip install fastapi uvicorn tinydb pydantic
    ```

4.  **Run the Server**:
    ```bash
    python main.py
    ```
    Or using uvicorn directly:
    ```bash
    uvicorn main:app --reload
    ```

5.  **Access**:
    Open your browser and go to `http://localhost:8000`.

## Usage Guide

### 1. Dashboard
Upon starting, the dashboard shows you the day's sales summary, low stock warnings, and recent transactions.

### 2. Managing Inventory
-   Navigate to the **Inventory** tab.
-   Click **"Add Product"** to create new items. Set name, price, stock quantity, and category.
-   Use the search bar to find items quickly.
-   Click the **Edit** (pencil) or **Delete** (trash) icons to manage existing items.

### 3. Making a Sale (POS)
-   Go to the **Point of Sale** tab.
-   Use the search box or category filter to find products.
-   Click on a product card to add it to the cart.
-   Adjust quantities (feature can be added in cart) or remove items.
-   Click **Checkout** to process the sale. The system automatically deducts stock.

### 4. Analytics
View sales trends and top-selling items (Coming Soon).

## File Structure

```
.
├── main.py          # FastAPI backend logic and database handling
├── index.html       # Single Page Application (SPA) frontend
└── shop_db.json     # Auto-generated TinyDB database file
```

## API Endpoints

-   `GET /api/products`: List all products.
-   `POST /api/products`: Create a new product.
-   `POST /api/products/update/{id}`: Update a product.
-   `DELETE /api/products/{id}`: Delete a product.
-   `POST /api/checkout`: Process a transaction.
-   `GET /api/dashboard`: Get dashboard statistics.

## Customization

-   **Port**: Edit `main.py` to change the port (default 8000).
-   **Categories**: Modify the `<select>` element in `index.html` and the backend logic to match your specific shop categories.

## License

MIT License - Feel free to use and modify for your own shop!
