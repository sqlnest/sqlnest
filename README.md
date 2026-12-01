# sqlnest

SQL practice for business analysts. Interactive sandbox with realistic data.

## Live Site
- **Landing page:** https://sqlnest.dev
- **SQL Sandbox:** https://sqlnest.dev/app/

## Project Structure

```
sqlnest/
├── index.html              # Landing page (marketing)
├── app/
│   ├── index.html          # SQL practice tool
│   ├── css/styles.css      # Dark theme
│   ├── js/                 # App logic
│   ├── data/ecommerce.sql  # Dataset (500 customers, 5K orders, etc.)
│   ├── challenges/         # 15 guided challenges
│   └── generate_data.py    # Regenerate dataset
└── README.md
```

## Tech Stack
- sql.js (SQLite in WebAssembly) — no backend
- CodeMirror 5 — SQL editor
- GitHub Pages — free hosting
- Vanilla JS + HTML/CSS — no framework

## Local Development
```bash
cd app && python3 -m http.server 8000
# Open http://localhost:8000
```