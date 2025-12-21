# Flask Festivals Management System

A web-based platform built with **Flask** for managing music festivals, artist bookings, and ticket sales, integrated with an **Oracle Database**.

## 🛠 Tech Stack
* **Backend:** Python (Flask)
* **Database:** Oracle Database (via SQLAlchemy & cx_Oracle)
* **Frontend:** HTML5, CSS3, Jinja2 Templates
* **Data Analysis:** Pandas & Plotly (for ticket price statistics)

## 📋 Key Features
* **Admin Dashboard:** Full CRUD operations for Festivals, Locations, and Artists.
* **User System:** Secure registration, login, and profile management.
* **Ticketing:** Browse available festivals and purchase tickets via a shopping cart.
* **Data Analytics:** Visual representation of ticket price distributions and event data.
* **Bulk Import:** Support for importing festival and location data from CSV files.

## 🚀 Quick Start
1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. Configure Database: Update your Oracle connection string in .flaskenv.

3. Run Application:
   ```bash
   python run.py
   ```
## 📂 Project Structure

- **`app/routes.py`** – Main application logic and routing  
- **`app/models/`** – Database schemas and Oracle connection setup  
- **`app/templates/`** – UI components and page layouts  
- **`app/static/`** – Assets and dynamically generated statistical graphs  
