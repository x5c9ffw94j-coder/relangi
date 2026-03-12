Restaurant Management System

A complete restaurant management application built with Flask and SQLite.

## Features

*   **Menu Management**: Categorized menu with images and details.
*   **Ordering System**: Cart, checkout, and order tracking.
*   **Staff & Inventory**: Manage staff shifts and inventory levels.
*   **Authentication**: User signup and login with OTP verification.
*   **Responsive UI**: Works on desktop and mobile devices.

## Setup

1.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Configure Environment Variables**
    Copy the example file to create your local environment configuration.
    ```bash
    cp .env.example .env
    ```
    Then, open the `.env` file and set a secure `SECRET_KEY`.

3.  **Run the Application**
    ```bash
    python app.py
    ```

4.  **Access the Application**
    Open `http://127.0.0.1:5000` in your browser.

## Configuration

The application is configured to run in debug mode by default. The database is automatically initialized in the `instance/` folder.

## GitHub Repository

You can view the source code at: https://github.com/premkumar/restaurant-management-system