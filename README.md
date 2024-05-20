
## Edit a file

You’ll start by editing this README file to learn how to edit a file in Bitbucket.

1. Click **Source** on the left side.
2. Click the README.md link from the list of files.
3. Click the **Edit** button.
4. Delete the following text: *Delete this line to make a change to the README from Bitbucket.*
5. After making your change, click **Commit** and then **Commit** again in the dialog. The commit page will open and you’ll see the change you just made.
6. Go back to the **Source** page.

---

## Create a file

Next, you’ll add a new file to this repository.

1. Click the **New file** button at the top of the **Source** page.
2. Give the file a filename of **contributors.txt**.
3. Enter your name in the empty file space.
4. Click **Commit** and then **Commit** again in the dialog.
5. Go back to the **Source** page.

Before you move on, go ahead and explore the repository. You've already seen the **Source** page, but check out the **Commits**, **Branches**, and **Settings** pages.

---

# Flask Social App Project

This is a Flask-based social application that includes JWT authentication, SQLAlchemy for database interactions, and SocketIO for real-time communication.

**Note: This project is currently under construction. Some features may be incomplete or subject to change.**


## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Contributing](#contributing)
- [License](#license)

## Features

- User authentication with JWT
- Real-time communication with SocketIO -- Coming soon.. in the process of running..
- RESTful APIs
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

git clone https://Cohen_Naama@bitbucket.org/myfirstflaskapp/social-app-server.git
cd social-app-server

### Step 2: Create and activate a virtual environment

python -m venv venv
source venv/bin/activate   # On Windows use `venv\Scripts\activate`

### Step 3: Install dependencies

pip install -r requirements.txt

### Step 4: Set up the database
Ensure you have SQL Server running and update the database connection string in app.py:

app.config['SQLALCHEMY_DATABASE_URI'] = 'mssql+pymssql://username:password@hostname:port/database'

Run the following command to create the database tables:

flask db upgrade

### Step 5: Run the application
Start the Flask development server.

flask run

