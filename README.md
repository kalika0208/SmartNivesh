# SmartNivesh — Personal Finance & Investment Management Platform

A full-stack web app to track income, expenses, savings goals, and an
investment portfolio, with a rule-based Financial Advisor that suggests
how to split your money across equity, debt, gold, and cash.

## Architecture (MVC, layered)

```
Browser (HTML/CSS/JS)
        │  fetch() with "Authorization: Bearer <JWT>"
        ▼
Controller layer   -> receives HTTP requests, no business logic here
        │
        ▼
Service layer       -> all the business logic / calculations live here
        │
        ▼
Repository layer    -> talks to the database (Spring Data JPA)
        │
        ▼
MySQL database
```

## Core logic explained simply

**JWT Authentication** — when you log in, the server creates a signed
token containing your email and an expiry time. Your browser stores it
and sends it back on every request. The server checks the signature
(nobody else can fake it without the secret key) and reads your email
back out - no database session-lookup needed on every request.

**SIP / Lump Sum Calculator** — standard compound-interest formulas
(see comments in `CalculatorService.java`). Nothing hidden: `FV = P(1+r)^n`
for lump sum, and the classic SIP maturity formula for monthly investing.

**Financial Advisor** — NOT a machine learning model. It's transparent
if/else logic using two well-known personal-finance rules:
1. Emergency fund = 6 months of expenses.
2. "100 minus your age" = suggested equity percentage (younger → more
   equity), nudged up/down based on your risk profile.

This was a deliberate choice: an interviewer can ask "why did it suggest
this number?" and you can point to the exact rule, instead of a black-box
model you can't explain.


## API summary

| Endpoint | Method | Auth required | Purpose |
|---|---|---|---|
| `/api/auth/register` | POST | No | Create account, returns JWT |
| `/api/auth/login` | POST | No | Login, returns JWT |
| `/api/income` | GET/POST | Yes | Manage income entries |
| `/api/expense` | GET/POST | Yes | Manage expenses |
| `/api/expense/by-category` | GET | Yes | Expenses grouped by category |
| `/api/investment` | GET/POST | Yes | Manage investment holdings |
| `/api/goals` | GET/POST | Yes | Manage savings goals |
| `/api/calculator/lump-sum` | POST | Yes | Lump-sum future value |
| `/api/calculator/sip` | POST | Yes | SIP future value |
| `/api/dashboard` | GET | Yes | Aggregated portfolio dashboard |
| `/api/advisor/suggestion` | GET | Yes | Rule-based investment suggestion |

Full request/response schemas are visible in Swagger UI.

## Resume description (copy-paste ready)

> **SmartNivesh — Personal Finance & Investment Platform** (Java 21, Spring
> Boot, Spring Security, JWT, Spring Data JPA, MySQL)
> Built a REST API backend with JWT-based stateless authentication,
> layered MVC architecture (Controller → Service → Repository), and global
> exception handling. Implemented a SIP/lump-sum investment calculator
> using standard compound-interest formulas, a portfolio dashboard with
> CAGR and profit/loss calculations, and a rule-based financial advisory
> engine that recommends asset allocation using the "100 minus age" rule
> and a 6-month emergency-fund rule. Documented all endpoints with
> Swagger/OpenAPI and covered core calculation logic with JUnit tests.

## What's included vs. good next steps to extend

**Included:** JWT auth, income/expense/investment/goal CRUD, SIP & lump-sum
calculator, CAGR & portfolio math, rule-based advisor, dashboard
aggregation API, global exception handling, input validation, Swagger
docs, JUnit tests, responsive-ish plain HTML/CSS/JS frontend with dark mode.
