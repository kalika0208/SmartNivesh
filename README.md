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

Every request that touches `/api/**` (except `/api/auth/**`) must include
a valid JWT in the `Authorization` header. `JwtAuthFilter` checks this on
every request before it reaches a controller.

## Folder structure

```
SmartNivesh/
├── pom.xml
├── schema.sql                      # reference SQL schema + ERD (auto-created by Hibernate)
├── src/main/java/com/smartnivesh/
│   ├── SmartNiveshApplication.java # entry point
│   ├── entity/                     # @Entity classes = database tables
│   │   ├── User.java
│   │   ├── Income.java
│   │   ├── Expense.java
│   │   ├── Investment.java
│   │   └── SavingsGoal.java
│   ├── dto/                        # request/response shapes (never expose entities directly)
│   ├── repository/                 # Spring Data JPA interfaces (no SQL to write!)
│   ├── service/                    # business logic + calculations
│   │   ├── AuthService.java
│   │   ├── CalculatorService.java      # SIP / lump-sum / CAGR math
│   │   ├── FinancialAdvisorService.java # rule-based suggestion engine
│   │   ├── DashboardService.java
│   │   └── ...
│   ├── controller/                 # REST endpoints
│   ├── security/                   # JWT generation + request filter
│   ├── exception/                  # custom exceptions + global handler
│   └── config/                     # Spring Security + Swagger config
├── src/main/resources/
│   ├── application.properties
│   └── static/                     # plain HTML/CSS/JS frontend
│       ├── index.html              # login/register
│       ├── dashboard.html
│       ├── transactions.html       # income & expenses
│       ├── investments.html
│       ├── calculator.html
│       └── advisor.html
└── src/test/java/.../service/
    ├── CalculatorServiceTest.java
    └── FinancialAdvisorServiceTest.java
```

## Why plain HTML/CSS/JS instead of React?

It does the exact same job (calls the REST API, shows the data) but every
file can be opened and understood top-to-bottom without a build step,
node_modules, or JSX syntax - better for you to explain confidently in an
interview. The backend is a proper REST API either way, so upgrading the
frontend to React later would only mean rewriting these HTML files -
zero backend changes needed.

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

## Setup

### 1. Prerequisites
- Java 21
- Maven
- MySQL running locally

### 2. Configure the database
Edit `src/main/resources/application.properties`:
```properties
spring.datasource.username=root
spring.datasource.password=YOUR_MYSQL_PASSWORD
```
The database `smartnivesh` and all tables are created automatically on
first run (`ddl-auto=update`) - you do not need to run `schema.sql`
manually, it's there purely for documentation/interview purposes.

### 3. Run it
```bash
cd SmartNivesh
mvn spring-boot:run
```

Then open **http://localhost:8080** in your browser — this loads the
login/register page.

### 4. API docs (Swagger)
Visit **http://localhost:8080/swagger-ui.html** to see and test every
endpoint. Click "Authorize", paste your JWT (get one from `/api/auth/login`),
and you can call protected endpoints straight from the docs page.

### 5. Run tests
```bash
mvn test
```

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

**Good to mention as "planned next steps" in an interview (shows maturity
about scope):**
- PDF export of monthly reports (e.g. using `iText` or `OpenPDF`).
- Real market-data API integration to auto-update `currentValue` for stocks.
- Notifications (e.g. email reminders for SIP due dates) via Spring's
  `@Scheduled` + an email starter.
- Migrate the frontend to React for a richer, componentized UI.
- Role-based access control if you add an admin panel.
