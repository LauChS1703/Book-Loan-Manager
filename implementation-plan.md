# Implementation Plan – Book Loan Manager

## 1. Project Overview

**Project:** Book Loan Manager  
**Language:** Python  
**Interface:** Console CLI  
**Testing framework:** Python `unittest`  
**Persistence:** Local file storage  
**Execution:** Docker

The objective is to develop a small Python application that manages book loans through a command-line interface.

The application will be designed with a simple modular architecture, separating user interaction, business logic and data persistence.

The implementation must follow the requirements defined in `requirements.md`.

---

## 2. Proposed Project Structure

```text
book-loan-manager/
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── services.py
│   ├── repositories.py
│   └── cli.py
│
├── tests/
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_services.py
│   ├── test_repositories.py
│   └── test_cli.py
│
├── data/
│   └── .gitkeep
│
├── reports/
│   └── .gitkeep
│
├── evidence/
│
├── requirements.md
├── implementation-plan.md
├── README.md
├── Dockerfile
└── .gitignore
```

### 2.1 Module Responsibilities

| Module | Responsibility |
|---|---|
| `main.py` | Application entry point and initialization. |
| `models.py` | Defines the data entities `Book`, `Reader` (with an auto-generated `reader_id`, e.g. `R-001`) and `Loan` (with an auto-generated `loan_id`, e.g. `L-001`). |
| `services.py` | Implements application business rules and loan operations. |
| `repositories.py` | Handles data storage and retrieval. |
| `cli.py` | Handles console menus, user input and output. |

### 2.2 Module Interfaces

The modules will communicate through simple and explicit interfaces.

- **Models:** Represent application entities and their attributes.
- **Services:** Receive requests from the CLI and coordinate business operations.
- **Repositories:** Provide methods to save, retrieve and update application data.
- **CLI:** Calls service methods and displays their results.
- **Main:** Creates the required components and starts the application.

Business logic must not depend directly on console input or file operations.

---

## 3. SOLID Principles

The following SOLID principles are relevant to this project.

### 3.1 Single Responsibility Principle (SRP)

**Problem:** Mixing console interaction, business rules and file management in a single class makes the application difficult to maintain.

**Participants:** `cli.py`, `services.py` and `repositories.py`.

**Benefit:** Each module has one clear responsibility. Changes to file storage do not require modifications to the console interface.

**Simpler alternative:** A single application module would be easier initially, but would become harder to maintain as functionality grows.

### 3.2 Dependency Inversion Principle (DIP)

**Problem:** Business logic should not be tightly coupled to a particular storage implementation.

**Participants:** Service classes and repository interfaces.

**Benefit:** The application can change its storage implementation without rewriting its business rules.

**Simpler alternative:** Directly accessing files from the service layer is simpler, but creates unnecessary dependencies.

For this small project, a lightweight repository interface or protocol is sufficient. A complex dependency injection framework is unnecessary.

### 3.3 Open/Closed Principle (OCP)

**Problem:** Adding a different storage implementation should not require modifying the existing business logic.

**Participants:** Repository abstraction and its implementations.

**Benefit:** New implementations can be introduced while keeping existing service logic unchanged.

**Simpler alternative:** Conditional statements for every storage type are easier initially but become increasingly difficult to maintain.

### 3.4 Principles Not Requiring Special Implementation

The remaining SOLID principles should not be implemented artificially.

- **Liskov Substitution Principle (LSP):** Relevant if different repository implementations or subclasses are introduced. They must respect the same contracts.
- **Interface Segregation Principle (ISP):** Small interfaces should be preferred over large interfaces containing unrelated operations.

The architecture should remain proportional to the application's actual complexity.

---

## 4. Design Patterns

### 4.1 Repository Pattern

**Problem:** Separating business logic from data storage.

**Participants:** Repository interface and repository implementation.

**Benefit:** Centralizes persistence operations and makes testing easier.

**Simpler alternative:** Reading and writing files directly in the service layer.

**Decision:** Use a lightweight repository abstraction.

### 4.2 Service Layer Pattern

**Problem:** Keeping business rules separate from user interaction.

**Participants:** Service classes and the CLI.

**Benefit:** Business operations can be tested independently of the console interface.

**Simpler alternative:** Putting business rules directly inside CLI functions.

**Decision:** Use a small service layer to centralize application operations.

### 4.3 Patterns to Avoid

The following patterns are not necessary for the initial application:

- Singleton: No global shared instance is required.
- Factory: There is no need for complex object creation.
- Observer: No event notification system is required.
- MVC: A full MVC architecture would introduce unnecessary complexity for a console application.

---

## 5. Development Plan

The implementation will follow small, ordered steps.

| Step | Development task | Requirements | Verification |
|---|---|---|---|
| 1 | Read `requirements.md` and this plan and list any ambiguities before writing code. | All (v1.0) | Ambiguities answered and recorded in `evidence/`. |
| 2 | Define the data models `Book`, `Reader` and `Loan` and their format validation (dates, publication year, email, phone, edition, copies). | REQ-01, REQ-02 | Model tests pass. |
| 3 | Define the repository interfaces and the JSON persistence (`books.json`, `readers.json`, `loans.json`) in the directory set by `BOOK_LOAN_DATA_DIR` (default `data/`). | REQ-04 | Persistence tests pass using a temporary data directory. |
| 4 | Implement the business services: catalogue, loans and returns, maximum of 4 active loans, overdue restriction, and listings of available books and overdue loans. Date-dependent operations accept an optional `reference_date`. | REQ-01, REQ-02, REQ-03 | Business logic tests pass (AC-01 to AC-04). |
| 5 | Implement the Markdown loan report export to `reports/loan_report.md`. | REQ-05 | Report test passes (AC-05). |
| 6 | Implement the console interface with a numbered menu that only calls service methods. | REQ-01 to REQ-05 | CLI tests pass. |
| 7 | Connect the application components in `main.py`. | REQ-01 to REQ-05 | Application starts and the menu works correctly. |
| 8 | Generate the README and the Dockerfile. | REQ-04 | README and Docker configuration are complete; data survives container replacement (AC-06). |
| 9 | Run the complete test suite. | REQ-01 to REQ-05 | `python -m unittest discover -s tests` passes. |
| 10 | Review the generated architecture. | — | No unnecessary complexity or duplicated logic (see Section 9). |

**Scope of v1.0:** this plan covers REQ-01 to REQ-05 only. **REQ-06 (due-soon alerts and reader overdue summary) is out of scope for v1.0** and must not be implemented now. It will be added later in a separate feature branch (`feature/due-soon-alerts`) for the v1.1 release.

**Key technical details from `requirements.md`:**

- **Deterministic dates:** every operation that evaluates overdue status (listing overdue loans, blocking new loans for overdue readers and exporting the report) accepts an optional `reference_date` (`YYYY-MM-DD`). If it is omitted, `date.today()` is used.
- **Markdown report:** the report is exported in Markdown (`.md`) to `reports/loan_report.md` and includes, for each loan, its ID, book title and ISBN, reader name and ID, reader email and phone, loan, due and return dates, and status (Active, Overdue or Returned).
- **Configurable data directory:** the JSON files are stored in the directory set by the `BOOK_LOAN_DATA_DIR` environment variable (default `data/`), so Docker can mount a persistent volume there.

All implementation tasks will be delegated to Antigravity CLI (`agy`), following the instructor's requirement that students must not write application code manually.

---

## 6. Testing Strategy

Testing will use Python's built-in `unittest` framework.

The following areas must be verified:

1. Data model creation and validation.
2. Repository operations and persistence.
3. Business rules and loan operations.
4. Valid and invalid user inputs.
5. Integration between the CLI and services.

The required test command is:

```bash
python -m unittest discover -s tests
```

Tests must be repeatable and independent of manual user interaction wherever possible:

- Tests that depend on dates must pass an explicit `reference_date`, so the results do not change with the day the tests are run.
- Tests that use persistence must work on a temporary data directory, never on the real `data/` folder.

---

## 7. Persistence Strategy

The application will use local file-based persistence.

The repository layer will be responsible for:

- Saving application data.
- Loading previously saved data.
- Updating stored information.
- Handling missing or invalid data files.

The actual storage format and validation rules must follow `requirements.md`:

- Data is stored in `books.json`, `readers.json` and `loans.json` inside the directory set by the `BOOK_LOAN_DATA_DIR` environment variable (default `data/`).
- Missing directories or files are created automatically as empty collections (`[]`).
- A malformed JSON file produces a clear error and is never overwritten.
- Invalid operations do not modify the stored JSON files.

The loan report is a separate output: it is exported in Markdown to `reports/loan_report.md` (REQ-05) and is not part of the stored data.

Docker execution must preserve the data through a persistent volume, allowing saved information to survive container replacement.

---

## 8. Docker Strategy

The application will be packaged using Docker.

The Docker configuration must:

- Use a suitable Python base image.
- Copy the application files.
- Configure the working directory.
- Provide the application entry point.
- Support execution of the test suite.
- Use persistent storage for application data: set `BOOK_LOAN_DATA_DIR=/app/data` and mount a volume there (for example `-v book_data:/app/data`).

The application and its tests (`python -m unittest discover -s tests`) must both be executed inside Docker.

---

## 9. SOLID and Architecture Audit

As Member 2, I will review the code generated by Antigravity CLI.

The audit will focus on:

| Audit area | What to verify |
|---|---|
| SRP | Each module has a clear responsibility. |
| DIP | Business logic is not unnecessarily coupled to storage. |
| OCP | New implementations can be added without excessive modification. |
| LSP | Implementations respect their declared contracts. |
| ISP | Interfaces do not contain unnecessary methods. |
| Duplication | Repeated business logic is avoided. |
| Complexity | No unnecessary abstractions or patterns exist. |
| Maintainability | Modules are understandable and easy to test. |

Any identified problems will be documented with:

1. Description of the finding.
2. Location in the code.
3. Why it is a problem.
4. Suggested improvement.
5. Verification of the correction.

Real findings will also be shared with the team for inclusion in the critical report.

---

## 10. Conclusion

The proposed architecture prioritizes simplicity, separation of responsibilities and maintainability.

The Repository Pattern and Service Layer Pattern provide sufficient structure for the Book Loan Manager without introducing unnecessary complexity.

The implementation will be generated by Antigravity CLI, tested using `unittest`, packaged with Docker and independently reviewed against the requirements and relevant SOLID principles.

The final architecture must remain proportional to the actual requirements of the project.
