# Resume Builder Application
**303105257 – Programming in Python with Full Stack Development**  
Parul University · Semester 4

## Syllabus Topics Covered

| Unit | Topic | Where |
|------|-------|-------|
| 1–2 | Python OOP (classes, encapsulation) | `app.py` – `DatabaseManager`, `UserModel`, `ResumeModel` |
| 1–2 | Exception handling | `app.py` – `@app.errorhandler` |
| 3 | SQLite CRUD operations | `app.py` – all model methods |
| 4 | Flask routing, HTTP methods, sessions | `app.py` – all `@app.route` |
| 4 | Templates | `templates/index.html` |
| 6 | RESTful API (GET/POST/PUT/DELETE) | `/api/resumes` endpoints |
| 6 | HTTP status codes | Every API response |

---

## Project Structure
```
resume-builder/
├── app.py              # Flask backend + REST API
├── templates/
│   └── index.html      # Frontend (single HTML file)
├── requirements.txt
├── vercel.json         # Vercel deployment config
├── .gitignore
└── README.md
```

---

## Run Locally

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open browser
# http://localhost:5000
```

---

## Push to GitHub

```bash
# Run these commands in your project folder
git init
git add .
git commit -m "Initial commit – Resume Builder"
git remote add origin https://github.com/aditya2005-alt/Resume-Builder-Application.git
git branch -M main
git push -u origin main
```

---

## Deploy to Vercel

### Option A – Vercel Dashboard (easiest)
1. Go to [vercel.com](https://vercel.com) → **New Project**
2. Import your GitHub repo `aditya2005-alt/Resume-Builder-Application`
3. Framework: **Other**
4. Click **Deploy** — done!

### Option B – Vercel CLI
```bash
npm i -g vercel
vercel login
vercel --prod
```

### Environment Variables (set in Vercel dashboard)
| Variable | Value |
|----------|-------|
| `SECRET_KEY` | any random string, e.g. `mysecretkey123` |
| `DB_PATH` | `/tmp/resume.db` |

> **Note:** Vercel serverless functions use `/tmp` for file storage. Data resets on cold starts. For persistent storage, swap SQLite for a hosted DB like [PlanetScale](https://planetscale.com) or [Neon](https://neon.tech) (free tiers available).

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/register` | Create account |
| POST | `/api/login` | Login |
| POST | `/api/logout` | Logout |
| GET | `/api/me` | Current user |
| GET | `/api/resumes` | List all resumes |
| POST | `/api/resumes` | Create resume |
| GET | `/api/resumes/:id` | Get one resume |
| PUT | `/api/resumes/:id` | Update resume |
| DELETE | `/api/resumes/:id` | Delete resume |
