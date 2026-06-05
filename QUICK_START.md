# AI Software Compiler — Quick Start

## Prerequisites

- Python 3.10+ (check: `python --version`)
- Node.js 16+ (check: `node --version`)
- Virtual environment already created at `venv/`

## 1. Backend Setup

Open **Terminal 1** and run:

```cmd
cd c:\Users\abc\Appgenerator\backend
..\venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

You should see:
```
Uvicorn running on http://127.0.0.1:8000
```

✅ Backend is ready when you see "Uvicorn running..."

## 2. Frontend Setup

Open **Terminal 2** and run:

```cmd
cd c:\Users\abc\Appgenerator\frontend
npm install
npm run dev
```

You should see:
```
VITE v5.x.x ready in xxx ms

➜  Local:   http://localhost:5173/
```

✅ Frontend is ready when you see "Local: http://localhost:5173"

## 3. Open Browser

Visit: **http://localhost:5173**

You should see the AI Software Compiler home page.

---

## Usage

### Compile Your First App

1. Click **"Start Compiling"** or go to `/generate`
2. Enter a prompt, e.g.:
   ```
   Build a CRM with contacts, deals, and pipeline stages.
   Roles: admin, sales rep. Dashboard with metrics.
   ```
3. Watch the compiler pipeline execute through all stages
4. See validation, repair, and execution reports
5. Download the ZIP or view details

### Inspect Compilation Stages

1. From project detail page, click **"Compiler View"**
2. Expand each stage to see JSON output
3. Verify Intent IR, Architecture, Schema, Validation, Repair, Execution results

### Run Benchmarks

1. Go to `/benchmark`
2. Select test type (Realistic, Edge Cases, or All)
3. Click **"Run Benchmark"**
4. View metrics: success rate, validation rate, repair rate, latency

---

## Common Issues & Fixes

### Backend Error: "No module named 'compiler'"

✅ **Fixed** — All compiler modules are now in `backend/compiler/`

If you still see this error:
```cmd
cd c:\Users\abc\Appgenerator\backend
python -c "from compiler.validation_engine import ValidationEngine; print('OK')"
```

### Backend Error: "API key must be set"

✅ **Fixed** — Config now loads from `.env` correctly

Verify:
```cmd
cd c:\Users\abc\Appgenerator\backend
python -c "from config import GEMINI_API_KEY; print('KEY LOADED' if GEMINI_API_KEY else 'MISSING')"
```

### Frontend Error: "Unexpected end of file"

✅ **Fixed** — Unclosed `</button>` tag in ProjectDetail.jsx is now closed

If you still see build errors:
```cmd
cd c:\Users\abc\Appgenerator\frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Rate Limit Errors on Gemini

The system now includes retry logic with exponential backoff. If you hit the free tier limit:
- Wait 1-2 minutes
- Try again — it will automatically retry with delays

---

## Project Structure

```
backend/
├── agents/           # Generation agents (7 files)
├── compiler/         # Validation, repair, execution (5 NEW files)
├── benchmark/        # Test framework (3 NEW files)
├── main.py          # HTTP API
├── config.py        # Configuration
└── requirements.txt

frontend/
├── src/pages/
│   ├── Home.jsx              # Landing
│   ├── Generate.jsx          # Compilation interface
│   ├── Projects.jsx          # Project list
│   ├── ProjectDetail.jsx     # Project view
│   ├── CompilerView.jsx      # Pipeline visualization (NEW)
│   └── Benchmark.jsx         # Metrics dashboard (NEW)
└── ...config files
```

---

## API Endpoints

### Generation
- `POST /api/generate` — Full pipeline
- `POST /api/generate/stream` — Streaming with progress

### Projects
- `GET /api/projects` — List projects
- `GET /api/projects/{id}` — Get project
- `GET /api/projects/{id}/download` — Download ZIP
- `DELETE /api/projects/{id}` — Delete project

### Benchmark
- `GET /api/benchmark/test-cases` — Available tests
- `POST /api/benchmark/run` — Run benchmarks
- `GET /api/benchmark/metrics` — View metrics

---

## Example Prompts

**Simple CRM:**
```
Build a customer relationship management system with:
- Contacts management
- Deal pipeline
- Activity tracking
Roles: admin, sales rep
```

**Learning Platform:**
```
Create an LMS with:
- Courses and lessons
- Quizzes and grades
- Student enrollment
Roles: admin, instructor, student
```

**Edge Case (Conflicting):**
```
Build an app where users can delete records but cannot delete records.
```

The compiler will detect the ambiguity and flag it.

---

## Monitoring

### Check Backend Logs

Look for these stages in order:
1. `intent` — Parsing prompt
2. `architecture` — Designing structure
3. `schema` — Building database
4. `api` — Generating endpoints
5. `auth` — Configuring security
6. `database_code` — Writing models
7. `ui` — Creating components
8. `validation` — Cross-layer checks
9. `repair` — Fixing issues
10. `execution` — Verifying output

### Check Frontend Network

Open browser DevTools (F12) → Network tab to see:
- `POST /api/generate/stream` — Streaming compilation
- Each stage emits a JSON event with status

### Benchmark Metrics

Historical metrics saved to:
```
backend/benchmark/metrics.json
```

---

## Need Help?

1. **Check logs** in your terminal windows
2. **Read** `README.md` for detailed architecture
3. **View** `IMPLEMENTATION_STATUS.md` for feature list
4. **Inspect** generated JSON output in Compiler View

---

## Next Steps

1. ✅ Start both servers
2. ✅ Go to http://localhost:5173
3. ✅ Compile your first app
4. ✅ Inspect the compiler pipeline
5. ✅ Run benchmarks to see metrics

Have fun compiling! 🚀
