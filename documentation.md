# Smart Grocery Price Aggregator - Documentation

## System Architecture

The project follows the **Model-View-Template (MVT)** architectural pattern standard in Django.

1.  **Presentation Layer (Templates & Static Files)**:
    *   **HTML/CSS/JS**: Renders the user interface.
    *   **AJAX (fetch API)**: Handles asynchronous search requests to the backend without reloading the page.
    *   **Chart.js**: Visualizes analytics data on the dashboard.

2.  **Application Logic Layer (Django Views & Services)**:
    *   **Aggregator App**: Core logic. `PriceAggregatorService` mocks external API calls/scraping to fetch prices.
    *   **Products App**: Manages static product data and platform information.
    *   **Dashboard App**: Aggregates logs to provide insights.
    *   **Accounts App**: Handles standard user authentication.

3.  **Data Access Layer (Django Models & ORM)**:
    *   Interacts with the SQL database (SQLite/MySQL).
    *   Models: `Product`, `Platform`, `PlatformPrice`, `SearchLog`, `User`.

## ER Diagram Explanation

*   **User Table**: Standard Django Auth user (ID, username, password, email).
*   **Product Table**: Stores unique grocery items (ID, name, category, image).
*   **Platform Table**: Stores supported websites (ID, name, base_url).
*   **PlatformPrice Table**: The junction/link table.
    *   `product_id` (FK to Product)
    *   `platform_id` (FK to Platform)
    *   `price` (Decimal)
    *   `last_updated` (DateTime)
    *   **Relationship**: Many-to-Many between Product and Platform with extra attributes (price).
*   **SearchLog Table**:
    *   `user_id` (FK to User, nullable)
    *   `query` (String)
    *   `timestamp` (DateTime)
    *   **Usage**: Tracks what users are searching for analytics.

## Resume Description

**Project: Smart Grocery Price Aggregator (Full-Stack Django)**
*   Designed and developed a web application to compare grocery prices across multiple platforms (BigBasket, Blinkit, Amazon), helping users identify the cheapest option.
*   **Tech Stack**: Python, Django, HTML5, CSS3, JavaScript, SQLite/MySQL.
*   **Key Features**:
    *   Real-time price comparison with mock aggregation logic.
    *   RESTful API endpoint for asynchronous search results with dynamic DOM manipulation.
    *   Admin Dashboard with data visualization (Chart.js) for search trends and platform availability.
    *   Secure user authentication system (Login/Register).
    *   Optimized database schema with normalized tables for products and pricing.

## Viva Questions & Answers

**Q1: What architectural pattern does Django follow?**
*A1: Django follows the MVT (Model-View-Template) pattern, which is slightly different from MVC. The 'View' in Django describes *which* data is presented (like the Controller in MVC), and the 'Template' describes *how* the data is presented (like the View in MVC).*

**Q2: How does the price comparison logic work?**
*A2: The `PriceAggregatorService` takes a search query, generates mock price data for configured platforms using a deterministic random seed (based on the query name), sorts the results by price in ascending order, and returns a JSON response. The frontend then highlights the first result as the cheapest.*

**Q3: Why use AJAX for search?**
*A3: AJAX allows us to fetch search results asynchronously. This improves user experience by not requiring a full page reload every time the user searches, making the application feel faster and more responsive.*

**Q4: How did you handle database relationships?**
*A4: I used a Foreign Key relationship. `PlatformPrice` links `Product` and `Platform`, effectively creating a Many-to-Many relationship with extra data (the price itself).*

**Q5: How would you scale this for real-world scraping?**
*A5: I would move the scraping logic to background tasks using Celery and Redis to avoid blocking the main server threads. I would also use tools like Selenium or Scrapy for actual data extraction and implement caching (Redis) to store recent prices.*
