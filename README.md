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
│   ├── data/ecommerce.sql  # Online store dataset (500 customers, 5K orders, etc.)
│   ├── data/claims.sql     # Fictional health insurance claims dataset (900+ members, 6K claims)
│   ├── challenges/         # 15 guided challenges per dataset
│   ├── generate_data.py    # Regenerate the online store dataset
│   └── generate_claims_data.py  # Regenerate the claims dataset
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