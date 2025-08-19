# 📌 Mini URL Shortener

A **minimal URL shortener** project built to demonstrate **MySQL, FastAPI, Flask, HTML, CSS** skills.
The project shortens long URLs into Base62 short codes and redirects users.

---

## 📂 Directory Structure

```
project-root/
│
├── backend/                  # FastAPI backend
│   ├── main.py               # FastAPI app (API + redirects)
│   └── utils.py              # Functions logic
│
├── frontend/                 # Flask frontend
│   ├── app.py                # Flask app serving HTML form
│   ├── templates/
│   │   └── index.html        # Basic HTML form
│   └── static/
│       └── style.css         # Basic CSS styling
├── requirements.txt          # Python dependencies
└── README.md                 # Documentation
```

---

## ⚙️ Setup Instructions

### 1. Install Dependencies

```bash
pip install fastapi uvicorn mysql-connector-python python-dotenv flask requests
```

---

### 2. Setup MySQL Database

Start MySQL shell:

```bash
mysql -u root -p
```

Inside MySQL:

```sql
CREATE DATABASE IF NOT EXISTS urldb;
USE urldb;
```

(The backend will auto-create the `urls` table.)

---

### 3. Run FastAPI Backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

* Runs at → `http://127.0.0.1:8000`
* Endpoints:

  * `POST /shorten` → Generate short URL
  * `GET /{short_code}` → Redirect to original

---

### 4. Run Flask Frontend

Open another terminal:

```bash
cd frontend
python app.py
```

* Runs at → `http://127.0.0.1:5000`
* Opens the HTML form to enter URLs

---

## ▶️ Usage

1. Open → [http://127.0.0.1:5000](http://127.0.0.1:5000)
2. Enter a long URL (e.g. `https://www.wikipedia.org/`)
3. Click **Shorten**
4. Copy the short URL returned (e.g. `http://127.0.0.1:8000/abcde`)
5. Paste it in your browser → Redirects to the original URL

---

## ✅ Skills Demonstrated

* **MySQL** → Database schema, queries, AUTO\_INCREMENT
* **FastAPI** → API development, request validation, redirects
* **Flask** → Frontend integration with backend API
* **HTML + CSS** → Form + styling for UI

