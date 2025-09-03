# Social App – Backend 💬 (Flask Server)

![Flask](https://img.shields.io/badge/backend-Flask-blue)
![Socket.IO](https://img.shields.io/badge/real--time-Socket.IO-purple)
![SQL Server](https://img.shields.io/badge/database-MSSQL-CC2927?logo=microsoftsqlserver&logoColor=white)
![JWT](https://img.shields.io/badge/auth-JWT-green)
![Bitbucket](https://img.shields.io/badge/repo-Bitbucket-0052CC?logo=bitbucket)

A **Flask-based backend** powering a full-stack social networking platform with real-time communication, authentication, and database management.  
This repository contains the **server-side implementation** – APIs, sockets, persistence, and domain logic.  
> ℹ️ The **frontend (React + Redux)** lives in a [separate repo](https://bitbucket.org/myfirstflaskapp/social-app-client/src/master/).

---

## Backend Highlights & Achievements

- **12+ domain models** (users, posts, comments, friends, likes, roles, notifications, etc.)  
- **30+ REST API endpoints** with secure access via JWT + custom Flask decorators  
- **Real-time chat & push notifications** using Socket.IO infrastructure  
- **Friend/follow logic** with mutual and one-way relationships  
- **Server-side pagination & filtering** – reduced payload size by ~80%  
- **Centralized logging system** for monitoring and debugging  
- **Database migrations** managed with Flask-Migrate on top of SQLAlchemy ORM  
- **CORS support** enabling seamless frontend–backend integration  
- **Organized with clear service modules** for easier maintenance and scalability

---

##  Tech Stack

**Backend:** Flask · SQLAlchemy · Flask-Migrate · JWT · Socket.IO  
**Database:** Microsoft SQL Server  
**Frontend (separate repo):** React · Redux · Axios Interceptors · Material-UI  
**DevOps (Planned):**  
- Bitbucket Pipelines (CI/CD)  
- Dockerized deployment  
- Azure cloud hosting

---

## 📂 Project Structure


```plaintext
social-app-server/
│
├── api/
│   ├── middleware/      # helpers & JWT decorators
│   ├── migrations/      # Flask-Migrate scripts
│   ├── service/         # domain logic + feature Blueprints (users, posts, messages, etc.)
│   └── sockets/         # Socket.IO events
│
├── app.py               # application entry point (registers Blueprints)
├── extensions.py        # init db, bcrypt, migrate, jwt, socketio
├── logging_config.py    # logging setup
├── models.py            # SQLAlchemy models
├── requirements.txt     # dependencies
└── README.md

```
---

##  Installation & Setup

### 1. Clone the repository
```bash
git clone https://bitbucket.org/myfirstflaskapp/social-app-server.git
cd social-app-server
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure the database
```bash
app.config['SQLALCHEMY_DATABASE_URI'] = "mssql+pymssql://username:password@host:port/dbname"
```

```bash
flask db upgrade
```
### 5. Run the server
```bash
cd api
flask run
```

Server will start at: [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 📌 Status

✅ Core backend features implemented: authentication, real-time chat, friends system, notifications  
🚧 In progress: DevOps setup (Bitbucket Pipelines for CI/CD)  

---

## 🖼️ Screenshots

### Feed
<img src="./screenshots/Feed.jpg" alt="Feed Screenshot" width="250"/>

### Feed with Friends Sidebar
<img src="./screenshots/Feed_Window.jpg" alt="Feeds Window Screenshot" width="250"/>

### Chat
<img src="./screenshots/Chat_Window.jpg" alt="Chat Screenshot" width="250"/>

### Profile
<img src="./screenshots/Profile_Window.jpg" alt="Profile Screenshot" width="250"/>

---

## 🔗 Related Repositories
- **Backend (this repo):** Flask + MSSQL + Socket.IO  
- **Frontend:** [Social App Client (React + Redux)](https://bitbucket.org/myfirstflaskapp/social-app-client/src/master/)
 

---

## 🗓️ Future Plans
- Dockerized deployment  
- Azure cloud hosting  
- CI/CD with Bitbucket Pipelines  

---

## 🤝 Why Bitbucket?
This project is intentionally hosted on **Bitbucket** to practice working with Bitbucket Pipelines, teams, and private repositories as part of a DevOps workflow.
