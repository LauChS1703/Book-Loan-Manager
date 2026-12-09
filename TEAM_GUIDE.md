# Team Guide — Book Loan Manager (HPI Unit 3.6: Agents Practice)

> **Language / Idioma:** [Español](#versión-en-español) | [English](#english-version)

---

<a name="versión-en-español"></a>
## Versión en Español

### 1. Resumen del Proyecto y Regla de Oro
Estamos construyendo **Book Loan Manager**, una aplicación pequeña en **Python 3.12** (librería estándar únicamente) con interfaz de consola (**CLI**), pruebas automáticas con `unittest` (`python -m unittest discover -s tests`), persistencia local en archivos **JSON** (`data/`) y exportación de informes en **Markdown (`.md`)**.

- **Especificación oficial:** Lee siempre [`requirements.md`](./requirements.md) antes de empezar cualquier tarea.
  - **Versión 1.0 (`REQ-01` a `REQ-05`):** Catálogo de libros y lectores, préstamos (máx. 4 activos, bloqueo si hay vencidos) y devoluciones, listado de disponibles y vencidos, persistencia JSON y exportación de informe `.md`, con validación estricta de entradas y `reference_date` determinista.
  - **Versión 1.1 (`REQ-06`, para la segunda rama de GitFlow):** Alertas de préstamos próximos a vencer (`<= 3` días) y resumen rápido de préstamos vencidos por lector.
- **Regla fundamental del profesor:** **Nadie escribe código de la aplicación a mano.** Todo el código fuente, los tests, el `README.md` final y el `Dockerfile` los genera **Antigravity CLI (`agy`)**. Nuestro trabajo es especificar, planificar, dirigir al agente, verificar de forma independiente y documentar honestamente los fallos reales que cometa. Si en algún momento hay que tocar algo manualmente, hay que registrarlo y explicar por qué.

---

### 2. Los 6 Pasos Obligatorios de la Práctica
1. **Especificar (`requirements.md`):** Usuario previsto, requisitos numerados, entradas válidas/inválidas, ejemplos de aceptación, persistencia local, exclusiones de alcance, interfaz, lenguaje y comando real de tests. *(Completado por Persona 1).*
2. **Planificar (`implementation-plan.md`):** Definir responsabilidades, interfaces, dependencias y pasos pequeños ordenados, conectando cada paso con los requisitos (`REQ-01`–`REQ-06`) y sus tests.
3. **Principios del curso (SOLID y Patrones):** Justificar en el plan los principios SOLID y patrones de diseño vistos en clase (problema, participantes, beneficio y alternativa más simple), manteniendo el diseño proporcional sin sobreingeniería.
4. **Delegar al agente (`agy`):** Pedir a Antigravity CLI que genere el código fuente, los tests, el `README.md` y el `Dockerfile`, ejecute los tests y corrija defectos.
5. **Empaquetar en Docker y verificar:** Construir la imagen, ejecutar la app y los tests **dentro de Docker**, comprobar los ejemplos de aceptación (`AC-01` a `AC-06`) y demostrar que los datos en `data/*.json` **sobreviven al eliminar y reemplazar el contenedor** (usando un volumen Docker y `BOOK_LOAN_DATA_DIR`).
6. **GitFlow y cambio v1.1:** Trabajar con `main`, `develop` y ramas `feature/*`, publicar una primera *release* con tag (`v1.0`) y luego añadir el requisito extra (`REQ-06`) en una nueva rama (`v1.1`). Usar `hotfix/*` solo si aparece un defecto real en producción (`main`).

---

### 3. Organización del Equipo (5 Personas) y Orden de Trabajo
Para no pisarnos ni malgastar la cuota semanal de Antigravity CLI, trabajamos **en orden secuencial**:

| Orden / Rol | Responsabilidades principales | Rama de trabajo |
| :--- | :--- | :--- |
| **Persona 1: Requisitos y Control de GitFlow** | Consolida `requirements.md`, crea el repo con `main` y `develop`, invita al equipo, revisa los Pull Requests antes de hacer *merge* y gestiona la primera *release* (`v1.0`) y `v1.1`. | `main`, `develop`, `release/*` |
| **Persona 2: Plan y Auditoría SOLID** | Redacta `implementation-plan.md` (arquitectura, módulos, pasos, SOLID y patrones). Después de que Persona 3 genere el código, audita si el agente violó algún principio, duplicó código o aplicó mal un patrón. | `feature/implementation-plan` |
| **Persona 3: Implementación v1.0 con `agy`** | *(Empieza solo cuando `implementation-plan.md` esté aprobado en `develop`)*. Ejecuta `agy` para generar la app v1.0, tests, `README.md` y `Dockerfile`. Guarda prompts, respuestas y salidas en `evidence/`. | `feature/core-app` |
| **Persona 4: Docker y Pruebas Independientes** | Revisa el `Dockerfile`, construye la imagen, ejecuta la app y `python -m unittest discover -s tests` **dentro de Docker**, verifica `AC-01` a `AC-06` y demuestra la persistencia al reemplazar el contenedor. | `feature/docker-verification` (si corrige algo) o `evidence/` |
| **Persona 5: Cambio v1.1, Informe y Slides** | Tras cerrar `v1.0`, usa `agy` para añadir `REQ-06` en una nueva rama (`v1.1`). Recopila todas las evidencias reales para redactar el **informe crítico (2–4 páginas)** y prepara la **presentación en inglés (máx. 7 min)**. | `feature/due-soon-alerts` |

---

### 4. Flujo GitFlow y Comandos Exactos (Antes, Durante y Después)

> **Regla estricta:** **NUNCA** hagáis commits directos en `main` ni en `develop`. Todo el trabajo se hace en una rama `feature/...` creada desde `develop`, y se integra mediante **Pull Request (PR)** hacia `develop` para que Persona 1 lo revise.

#### A) Antes de empezar tu tarea
```bash
# 1. Clona el repositorio (solo la primera vez)
git clone <URL_DEL_REPOSITORIO>
cd book-loan-manager

# 2. Asegúrate de estar en develop y tener la última versión aprobada
git switch develop
git pull origin develop

# 3. Crea tu propia rama desde develop
git switch -c feature/nombre-de-tu-tarea
# Ejemplos:
#   Persona 2: git switch -c feature/implementation-plan
#   Persona 3: git switch -c feature/core-app
#   Persona 4: git switch -c feature/docker-verification
#   Persona 5: git switch -c feature/due-soon-alerts
```

#### B) Durante tu trabajo
```bash
# Ver qué archivos has modificado o añadido
git status

# Guardar tus avances (recuerda añadir evidencias en la carpeta evidence/)
git add .
git commit -m "tipo: descripción corta del cambio"
# Ejemplos de mensajes:
#   "docs: add implementation plan with SOLID and patterns"
#   "feat: implement book loan manager v1.0 via agy"
#   "test: add docker persistence verification evidence"
```

#### C) Después de terminar tu tarea
```bash
# Subir tu rama a GitHub
git push -u origin feature/nombre-de-tu-tarea
```
1. Entra en GitHub y pulsa **Compare & pull request**.
2. Comprueba que la rama destino (**base**) sea **`develop`** (¡nunca `main`!).
3. Avisa a **Persona 1** para que revise los cambios (`Files changed`), deje comentarios si hace falta y apruebe el *merge*.

---

### 5. Cómo Usar Antigravity CLI (`agy`) Sin Agotar la Cuota Semanal
El plan gratuito individual usa una cuenta personal de Google (sin API key) y tiene una **cuota semanal limitada**. Para no quedarnos sin cuota:
1. **Instalación:**
   - **Windows (PowerShell):** `irm https://antigravity.google/cli/install.ps1 | iex`
   - **macOS / Linux (Terminal):** `curl -fsSL https://antigravity.google/cli/install.sh | bash`
   - Verifica en una nueva terminal: `agy --version`
2. **Inicio de sesión:** Ejecuta `agy` dentro de la carpeta del proyecto (`cd book-loan-manager`), elige **Google OAuth** e inicia sesión con tu cuenta personal de Google.
3. **Vigila tu cuota:** Usa `agy usage` en terminal o `/usage` dentro del chat del agente.
4. **Reglas de oro del equipo:**
   - **No lanzar todos a la vez lo mismo:** Respetad los turnos de la tabla anterior.
   - **Leer antes de programar:** Antes de pedir código a `agy`, pídele que lea `requirements.md` e `implementation-plan.md` y señale ambigüedades o dudas. Las correcciones repetidas consumen mucha más cuota que un buen plan inicial.

---

### 6. Carpeta `evidence/` y Entregables Finales
- **Qué guardar en `evidence/`:** Commits de entrada, prompts relevantes enviados a `agy`, respuestas del agente, salidas reales de comandos (`unittest`, `docker build`, `docker run`), capturas de revisión de Pull Requests y pruebas de persistencia. **No inventar fallos:** si algo funcionó, documentar los checks reales y analizar una limitación real o mejora detectada.
- **Entregables finales de la práctica:**
  1. **Enlace al repositorio Git** (historial real de GitFlow, código, tests, `Dockerfile`, `README.md` reproducible y carpeta `evidence/`).
  2. **Informe crítico en PDF (2–4 páginas, sin contar evidencias):**
     - *Solicitado vs. entregado* (identificar agente, modelo y entorno; mapear requisitos a comportamiento real y distinguir afirmaciones del agente vs. checks propios).
     - *Fallos y causas* (al menos **2 hallazgos concretos**: petición, resultado, evidencia, causa probable, corrección y verificación posterior).
     - *Calidad del código y patrones* (comparar `implementation-plan.md` con el código real: SOLID, duplicación, complejidad, patrones omitidos o mal aplicados).
     - *GitFlow y límites del sistema* (secuencia real de ramas/commits/revisiones, quién hizo cada acción y comparación entre `v1.0` y `v1.1`).
  3. **Presentación en inglés (máx. 7 minutos):** Archivo editable + PDF. Mostrar brevemente la app, explicar el diseño aprobado, el flujo con el agente, el GitFlow real, al menos un fallo/limitación importante con su evidencia y qué cambiaríais en el sistema o en las instrucciones.

---
---

<a name="english-version"></a>
## English Version

### 1. Project Overview & Golden Rule
We are building **Book Loan Manager**, a small **Python 3.12** application (Standard Library only) with a **Command-Line Interface (CLI)**, automated tests using `unittest` (`python -m unittest discover -s tests`), local **JSON** persistence (`data/`), and **Markdown (`.md`)** loan report export.

- **Official specification:** Always read [`requirements.md`](./requirements.md) before starting any task.
  - **Version 1.0 (`REQ-01` to `REQ-05`):** Book and reader catalogue, loan registration (max 4 active loans, block overdue readers) and returns, listing available books and overdue loans, JSON persistence, `.md` report export, strict input validation, and deterministic `reference_date`.
  - **Version 1.1 (`REQ-06`, for the second GitFlow branch):** Due-soon loan alerts (`<= 3` days) and a quick summary of overdue loans per reader.
- **Professor's Golden Rule:** **Team members must NOT write application code manually.** All source code, tests, final `README.md`, and `Dockerfile` must be generated by **Antigravity CLI (`agy`)**. Our job is to specify, plan, steer the agent, verify independently, and honestly document real failures. Any manual edit must be recorded along with why it was needed.

---

### 2. The 6 Mandatory Project Steps
1. **Specify (`requirements.md`):** Intended user, numbered requirements, valid/invalid inputs, acceptance examples, local persistence, scope exclusions, interface, language, and actual test command. *(Completed by Person 1).*
2. **Plan (`implementation-plan.md`):** Define responsibilities, interfaces, dependencies, and small ordered implementation steps, linking each step to requirements (`REQ-01`–`REQ-06`) and verification checks.
3. **Apply course principles (SOLID & Patterns):** Justify relevant SOLID principles and design patterns studied in class (problem, participants, benefit, and simpler alternative), keeping the design proportional without over-engineering.
4. **Delegate implementation (`agy`):** Ask Antigravity CLI to create source code, tests, `README.md`, and `Dockerfile`, run tests, and fix defects.
5. **Package in Docker & verify:** Build the Docker image, run the app and tests **inside Docker**, verify acceptance examples (`AC-01` to `AC-06`), and demonstrate that data in `data/*.json` **survives container deletion and replacement** (using a Docker volume and `BOOK_LOAN_DATA_DIR`).
6. **GitFlow & v1.1 change:** Use `main`, `develop`, and `feature/*` branches, create a first release with a tag (`v1.0`), and then add one small requirement (`REQ-06`) in a new branch (`v1.1`). Use `hotfix/*` only for a real defect in production (`main`).

---

### 3. Team Organization (5 People) & Work Order
To avoid conflicts and preserve our weekly Antigravity CLI quota, we work **in sequential order**:

| Order / Role | Main Responsibilities | Working Branch |
| :--- | :--- | :--- |
| **Person 1: Requirements & GitFlow Control** | Consolidates `requirements.md`, sets up the repo with `main` and `develop`, invites the team, reviews Pull Requests before merging, and manages the first release (`v1.0`) and `v1.1`. | `main`, `develop`, `release/*` |
| **Person 2: Plan & SOLID Audit** | Writes `implementation-plan.md` (architecture, modules, steps, SOLID, and patterns). After Person 3 generates code, audits whether the agent violated principles, duplicated code, or misapplied patterns. | `feature/implementation-plan` |
| **Person 3: Core Implementation with `agy`** | *(Starts only after `implementation-plan.md` is approved in `develop`)*. Runs `agy` to generate v1.0 app, tests, `README.md`, and `Dockerfile`. Saves prompts, responses, and outputs in `evidence/`. | `feature/core-app` |
| **Person 4: Docker & Independent Testing** | Reviews `Dockerfile`, builds the image, runs the app and `python -m unittest discover -s tests` **inside Docker**, checks `AC-01`–`AC-06`, and proves data persistence across container replacement. | `feature/docker-verification` (if fixes needed) or `evidence/` |
| **Person 5: v1.1 Change, Report & Slides** | After `v1.0` is released, uses `agy` to add `REQ-06` in a new branch (`v1.1`). Collects real evidence to write the **critical report (2–4 pages)** and prepares the **English presentation (max 7 min)**. | `feature/due-soon-alerts` |

---

### 4. GitFlow Workflow & Exact Commands (Before, During, After)

> **Strict rule:** **NEVER** commit directly to `main` or `develop`. Always work on a `feature/...` branch created from `develop` and integrate via a **Pull Request (PR)** targeting `develop` for Person 1 to review.

#### A) Before starting your task
```bash
# 1. Clone the repository (first time only)
git clone <REPOSITORY_URL>
cd book-loan-manager

# 2. Switch to develop and pull the latest approved changes
git switch develop
git pull origin develop

# 3. Create your feature branch from develop
git switch -c feature/your-task-name
# Examples:
#   Person 2: git switch -c feature/implementation-plan
#   Person 3: git switch -c feature/core-app
#   Person 4: git switch -c feature/docker-verification
#   Person 5: git switch -c feature/due-soon-alerts
```

#### B) During your work
```bash
# Check modified or untracked files
git status

# Stage and commit your progress (remember to save evidence in evidence/)
git add .
git commit -m "type: short description of change"
# Examples:
#   "docs: add implementation plan with SOLID and patterns"
#   "feat: implement book loan manager v1.0 via agy"
#   "test: add docker persistence verification evidence"
```

#### C) After finishing your task
```bash
# Push your branch to GitHub
git push -u origin feature/your-task-name
```
1. Open GitHub and click **Compare & pull request**.
2. Ensure the target (**base**) branch is **`develop`** (never `main`!).
3. Notify **Person 1** to review `Files changed`, leave feedback if needed, and merge.

---

### 5. Using Antigravity CLI (`agy`) Without Exhausting Weekly Quota
The individual free plan uses a personal Google Account (no API key needed) and has a **limited weekly quota**:
1. **Install:**
   - **Windows (PowerShell):** `irm https://antigravity.google/cli/install.ps1 | iex`
   - **macOS / Linux (Terminal):** `curl -fsSL https://antigravity.google/cli/install.sh | bash`
   - Verify in a new terminal: `agy --version`
2. **Sign in:** Run `agy` inside the project folder (`cd book-loan-manager`), choose **Google OAuth**, and sign in with your personal Google account.
3. **Check quota:** Run `agy usage` in terminal or `/usage` inside an agent chat.
4. **Team rules:**
   - **Do not run the same prompt simultaneously:** Follow the sequential turn order above.
   - **Read before coding:** Ask `agy` to read `requirements.md` and `implementation-plan.md` and identify ambiguities before writing code. Repeated fixes consume much more quota than small, well-planned steps.

---

### 6. `evidence/` Folder & Final Deliverables
- **What to store in `evidence/`:** Input commits, relevant agent prompts/responses, actual command and test outputs (`unittest`, `docker build`, `docker run`), PR review screenshots, and persistence checks. **Do not invent failures:** if something worked, show the checks and discuss a demonstrated limitation or improvement.
- **Final deliverables:**
  1. **Git repository / link** (actual GitFlow history, source, tests, `Dockerfile`, reproducible `README.md`, and `evidence/` folder).
  2. **Critical report PDF (2–4 pages, excluding evidence):**
     - *Requested vs. delivered* (agent, model, environment; map requirements to behavior and distinguish agent claims from your own checks).
     - *Failures and causes* (at least **2 concrete findings**: request, result, evidence, likely cause, correction, and subsequent check).
     - *Code quality and patterns* (compare `implementation-plan.md` with actual code: SOLID, duplication, complexity, omitted or misapplied patterns).
     - *GitFlow and system limits* (actual branch/commit/review sequence, who performed each action, and comparison between `v1.0` and `v1.1`).
  3. **English presentation (up to 7 minutes):** Editable file + PDF. Briefly show the app, then explain the approved design, agent workflow, actual GitFlow, at least one important failure/limitation with evidence, and what you would change in the system or instructions.
