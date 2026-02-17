# Smart Grocery Price Aggregator

A web application to compare grocery prices across multiple platforms (BigBasket, Blinkit, Amazon Fresh).

## Features
*   **Search Aggregator**: Mocked price fetching from multiple sources.
*   **Price Comparison**: Automatically highlights the cheapest option.
*   **User Accounts**: Register, Login, Logout.
*   **Dashboard**: Admin analytics with charts (Search Trends, Platform Availability).
*   **REST API**: `/api/search/?q=item` endpoint.

## Tech Stack
*   **Frontend**: HTML5, CSS3, JavaScript (Fetch API, Chart.js)
*   **Backend**: Python, Django 5.x
*   **Database**: SQLite (default) / MySQL (configurable)

## Setup Instructions

### Prerequisites
*   Python 3.8+ installed.

### Installation

1.  **Clone/Navigate to the project directory**:
    ```bash
    cd "project1"
    ```

2.  **Install Django** (if not installed):
    ```bash
    pip install django
    ```

3.  **App & Database Setup**:
    Run migrations to create database tables.
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

4.  **Create Superuser** (for Admin & Dashboard access):
    ```bash
    python manage.py createsuperuser
    ```
    Follow the prompts to set a username and password.

5.  **Run the Server**:
    ```bash
    python manage.py runserver
    ```

6.  **Access the App**:
    *   **Home/Search**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
    *   **Admin Panel**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
    *   **Dashboard**: [http://127.0.0.1:8000/dashboard/](http://127.0.0.1:8000/dashboard/) (Must be logged in as Superuser)

## Project Structure
*   `grocery_aggregator/`: Project settings.
*   `accounts/`: User authentication logic.
*   `products/`: Database models for products and prices.
*   `aggregator/`: Main search service and logic.
*   `dashboard/`: Analytics logic and charts.
*   `templates/`: HTML files.
*   `static/`: CSS and JS files.

## Notes
*   **Mock Data**: The price results are simulated using a deterministic random algorithm based on the search query. This ensures consistent results for the same query without external scraping dependencies.
