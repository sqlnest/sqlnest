# SQL Practice for Business Analysts

A free, browser-based SQL practice tool with realistic e-commerce data. No backend required — runs entirely in the browser using [sql.js](https://sql.js.org/) (SQLite compiled to WebAssembly).

## Features

- **Real SQL execution** — write and run real SQL queries in your browser
- **Realistic dataset** — 500 customers, 200 products, 5,000 orders, 12,000+ order items, 2,000+ reviews
- **15 guided challenges** — from beginner (SELECT, WHERE, GROUP BY) to advanced (window functions, CTEs, RFM analysis)
- **Tiered hints** — conceptual → structural → near-answer → expected output (never reveals the SQL answer directly)
- **Instant feedback** — validates your answer and tells you what's wrong
- **Schema browser** — explore table structures and relationships
- **Progress tracking** — saved in browser localStorage
- **Dark theme** — easy on the eyes

## Quick Start

### Option 1: Open directly
Just open `index.html` in any modern browser. No build step, no server needed.

### Option 2: Local server (recommended for fetch() to work)
```bash
cd sql-practice-tool
python3 -m http.server 8000
# Then open http://localhost:8000
```

### Option 3: Deploy to GitHub Pages
1. Create a GitHub repo
2. Push this folder's contents
3. Go to Settings → Pages → Deploy from branch → main → / (root)
4. Your tool is live at `https://yourusername.github.io/repo-name`

## Project Structure

```
sql-practice-tool/
├── index.html              # Main page
├── css/
│   └── styles.css          # Dark theme styles
├── js/
│   ├── app.js              # Main app logic, query runner
│   ├── database.js         # sql.js init, schema definitions
│   ├── editor.js           # CodeMirror SQL editor
│   ├── challenges.js       # Challenge system, validation, hints
│   └── progress.js         # localStorage progress tracking
├── data/
│   └── ecommerce.sql       # Generated dataset (CREATE + INSERT)
├── challenges/
│   └── ecommerce.json      # Challenge definitions
├── generate_data.py         # Python script to regenerate data
└── README.md
```

## Regenerating Data

```bash
python3 generate_data.py
```

This regenerates `data/ecommerce.sql` with fresh (but reproducible, seed=42) data.

## Challenge Difficulties

- **Beginner** (ec-001 to ec-004): SELECT, WHERE, ORDER BY, GROUP BY, COUNT
- **Intermediate** (ec-005 to ec-010, ec-014, ec-015): JOINs, LEFT JOINs, HAVING, date functions, subqueries
- **Advanced** (ec-011 to ec-013): Window functions, CTEs, RANK, LAG, RFM analysis

## Tech Stack

- [sql.js](https://sql.js.org/) — SQLite in WebAssembly (no backend)
- [CodeMirror 5](https://codemirror.net/) — SQL editor with syntax highlighting
- Vanilla JS + HTML/CSS — no framework, no build step
- GitHub Pages — free hosting

## License

MIT