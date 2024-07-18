
# Flask Social App Project

This is a Flask-based social application that includes JWT authentication, SQLAlchemy for database interactions, and SocketIO for real-time communication.

**Note: This project is currently under construction. Some features may be incomplete or subject to change.**


## Table of Contents

- [Features](#features)
- [Installation](#installation)


## Features

- User authentication with JWT
- Real-time communication with SocketIO for a real-time notification and update system.
- Real-time Chat System: Supports real-time messaging between users with notifications.
- APIs-Application Programming Interface,
- Swagger for API documentation -- Currently inactive
- SQLAlchemy for database management
- Flask-Migrate for database migrations
- CORS support

## Installation

Follow these steps to get the project up and running on your local machine.

### Prerequisites

- Python 3.8 or higher
- SQL Server
- Git
- Virtual environment (recommended)

### Step 1: Clone the repository

Clone the project repository from Bitbucket.

~~~~
git clone https://Cohen_Naama@bitbucket.org/myfirstflaskapp/social-app-server.git
cd social-app-server
~~~~

### Step 2: Create and activate a virtual environment

~~~~
python -m venv venv
source venv/bin/activate   # On Windows use `venv\Scripts\activate`
~~~~

### Step 3: Install dependencies

~~~~
pip install -r requirements.txt
~~~~

### Step 4: Set up the database
Ensure you have SQL Server running and update the database connection string in app.py:

~~~~
app.config['SQLALCHEMY_DATABASE_URI'] = 'mssql+pymssql://username:password@hostname:port/database'
~~~~

Run the following command to create the database tables:

~~~~
flask db upgrade
~~~~

### Step 5: Run the application
Start the Flask development server.

~~~~
flask run
~~~~
