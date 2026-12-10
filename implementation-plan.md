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
| `models.py` | Defines the main data entities, such as Book and Loan. |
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

| Step | Development task | Verification |
|---|---|---|
| 1 | Review `requirements.md` and identify ambiguities. | All requirements are understood. |
| 2 | Define the data models. | Model tests pass. |
| 3 | Define repository interfaces and local persistence. | Persistence tests pass. |
| 4 | Implement business services. | Business logic tests pass. |
| 5 | Implement the console interface. | CLI tests pass. |
| 6 | Connect the application components. | Application starts and works correctly. |
| 7 | Generate documentation and Dockerfile. | README and Docker configuration are complete. |
| 8 | Run the complete test suite. | `python -m unittest` passes. |
| 9 | Review the generated architecture. | No unnecessary complexity or duplicated logic. |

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
python -m unittest
```

Tests must be repeatable and independent of manual user interaction wherever possible.

---

## 7. Persistence Strategy

The application will use local file-based persistence.

The repository layer will be responsible for:

- Saving application data.
- Loading previously saved data.
- Updating stored information.
- Handling missing or invalid data files.

The actual storage format and validation rules must follow `requirements.md`.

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
- Use persistent storage for application data.

The application and its tests must both be executed inside Docker.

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
