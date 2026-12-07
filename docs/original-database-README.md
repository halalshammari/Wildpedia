# Wildpedia – Database & Animal Encyclopedia

## 1. Overview

This module implements the database and animal encyclopedia components of Wildpedia: AI-Powered Animal Identification and Information System, following the final Software Design Description (SDD).

### Implemented Features

- PostgreSQL database with five relational tables.
- Dataset containing 50 animal categories.
- Animal encyclopedia with photographs.
- Detailed animal profiles and taxonomic information.
- Case-insensitive animal search.
- Habitat, conservation status and risk-level filtering.
- Animal safety warnings and guidance.
- REST API integration.
- Responsive React interface.
- Database backup and restoration.

## 2. Technologies

| Technology | Purpose |
|---|---|
| PostgreSQL 19 | Database management |
| Python 3.10 | Backend development |
| SQLAlchemy | Database connection and operations |
| FastAPI | REST API development |
| Uvicorn | Backend server |
| React | Frontend development |
| Tailwind CSS | User interface styling |
| Vite | Frontend development server |
| Pillow | Image processing |

## 3. Database Structure

The database consists of five relational tables:

| Table | Description |
|---|---|
| users | Stores registered user accounts |
| sessions | Stores authentication sessions |
| species | Stores animal information and safety guidance |
| favorites | Stores users' favorite animals |
| scan_history | Stores animal identification history |

The database includes primary keys, foreign keys, unique constraints, validation constraints and indexes.

## 4. Database Setup

Install PostgreSQL 19 and pgAdmin 4.

Create a new database named `wildpedia`.

### Option A – SQL Scripts

Execute the following SQL files in order using pgAdmin Query Tool:

1. `schema.sql` – Creates database tables, relationships and indexes.
2. `schema_update.sql` – Adds the conservation-status validation constraint.
3. `seed_species.sql` – Inserts the 50 animal records.
4. `update_conservation.sql` – Updates conservation statuses.
5. `test_queries.sql` – Tests search, filtering and safety information.
6. `final_validation.sql` – Validates the final database records.

### Option B – Database Backup

Alternatively, restore `wildpedia.backup` into an empty PostgreSQL database named `wildpedia`.

Use the PostgreSQL 19 command-line utility:

```powershell
& "C:\Program Files\PostgreSQL\19\bin\pg_restore.exe" -h localhost -p 5432 -U postgres -W --exit-on-error -d wildpedia -v "wildpedia.backup"
```

Run this command from the folder containing the backup file. Enter your local PostgreSQL password when requested.

The backup contains the database structure, animal records, relationships, constraints and indexes.

**Important:** Use either Option A or Option B. Do not execute both methods on the same database.

## 5. Backend Setup

Open the `Implementation` folder in Visual Studio Code.

### Step 1 – Create a Virtual Environment

```powershell
python -m venv .venv
```

### Step 2 – Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3 – Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 4 – Configure Database Credentials

Copy `.env.example` and rename the copy to `.env`.

Update the database configuration:

```ini
DB_HOST=localhost
DB_PORT=5432
DB_NAME=wildpedia
DB_USER=postgres
DB_PASSWORD=YOUR_PASSWORD
```

Replace `YOUR_PASSWORD` with your local PostgreSQL password.

### Step 5 – Test the Database Connection

```powershell
python test_connection.py
```

Expected output:

```text
Database connected successfully!
Total animals: 50
```

### Step 6 – Start the Backend Server

```powershell
python -m uvicorn main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

## 6. Frontend Setup

Install Node.js and npm before running the frontend.

Open a separate terminal inside the `Implementation` folder.

Execute:

```powershell
cd frontend
npm ci
npm run dev
```

Open the following URL:

http://localhost:5173

Both the backend and frontend servers must remain running while using the application.

## 7. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/species | Retrieves, searches and filters animal records |
| GET | /api/species/{id} | Retrieves an individual animal profile and safety information |

### Supported Query Parameters

- `name`
- `habitat`
- `conservation_status`
- `risk_level`

### Example Requests

Retrieve all animals:

```text
/api/species
```

Search for an animal:

```text
/api/species?name=bear
```

Filter by risk level:

```text
/api/species?risk_level=High
```

Filter by conservation status:

```text
/api/species?conservation_status=Vulnerable
```

Combine search and filtering:

```text
/api/species?name=bear&risk_level=High
```

The encyclopedia endpoints are publicly accessible and do not require authentication.

## 8. Animal Dataset

The database contains 50 animal categories corresponding to the classes supported by the trained AI model.

Each animal record contains:

- Common name.
- Scientific name or taxonomic group.
- Taxonomic class, order and family.
- Habitat.
- Diet.
- Behavior.
- Conservation status.
- Risk level.
- Hazard classification.
- Safety and first-aid guidance, when applicable.

Animal photographs are stored in:

`Implementation/frontend/public/animals/`

The `species.csv` file provides an editable copy of the animal information.

The `prepare_images.py` script can optionally regenerate the animal photographs from a local dataset. Running this script is not required when the photographs are already available.

## 9. Database Validation Results

### General Validation

| Validation | Result |
|---|---:|
| Total animal records | 50 |
| Unique animal names | 50 |
| Duplicate animal names | 0 |
| Database tables | 5 |
| Animals marked as hazardous | 34 |
| Hazardous records missing safety guidance | 0 |

### Risk-Level Distribution

| Risk Level | Number of Records |
|---|---:|
| Low | 16 |
| Moderate | 22 |
| High | 12 |
| Total | 50 |

### Conservation-Status Distribution

| Conservation Status | Number of Records |
|---|---:|
| Least Concern | 3 |
| Vulnerable | 3 |
| Endangered | 1 |
| Not applicable | 6 |
| Varies by species | 37 |
| Pending verification | 0 |
| Total | 50 |

Broad animal categories use the conservation status "Varies by species" when a single conservation classification cannot accurately represent the entire group.

The conservation statuses of seven individually identified animal species were updated using global IUCN Red List classifications.

## 10. Functionality Testing

The following functionality tests were completed successfully during local development:

| Test | Result |
|---|---|
| Database creation | Passed |
| Animal data insertion | Passed |
| Database search | Passed |
| Risk-level filtering | Passed |
| Safety information retrieval | Passed |
| Python database connection | Passed |
| Retrieve all animal records through API | Passed |
| Search animals through API | Passed |
| Filter animals through API | Passed |
| Retrieve individual animal profiles | Passed |
| React frontend connection | Passed |
| Display animal photographs | Passed |
| Encyclopedia search and filtering | Passed |
| Combined search and filters | Passed |
| Animal profile display | Passed |
| Safety warning display | Passed |
| Clear filters | Passed |
| Empty search results | Passed |
| Initial database backup restoration | Passed |

Testing screenshots are available in the `Testing_Screenshots` folder.

The database backup must be regenerated after the conservation-status update, and the updated archive should be verified before final delivery.

## 11. Project Structure

```text
wildpedia_database/
│
├── Implementation/
│   ├── database.py
│   ├── main.py
│   ├── species_api.py
│   ├── test_connection.py
│   ├── prepare_images.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── .gitignore
│   │
│   └── frontend/
│       ├── public/
│       │   └── animals/
│       ├── src/
│       │   ├── App.jsx
│       │   ├── Encyclopedia.jsx
│       │   ├── App.css
│       │   ├── index.css
│       │   └── main.jsx
│       ├── package.json
│       ├── package-lock.json
│       ├── vite.config.js
│       └── index.html
│
├── Testing_Screenshots/
├── schema.sql
├── schema_update.sql
├── seed_species.sql
├── update_conservation.sql
├── species.csv
├── test_queries.sql
├── final_validation.sql
├── wildpedia.backup
└── README.md
```

## 12. Integration Notes

The module is designed to support integration with the remaining Wildpedia components.

- `database.py` provides the shared PostgreSQL connection and database sessions.
- `species_api.py` provides the animal encyclopedia API router.
- `main.py` provides the standalone FastAPI application entry point for local testing.
- `Encyclopedia.jsx` provides the reusable encyclopedia interface.
- `App.jsx` provides a standalone frontend entry point for testing the encyclopedia.

When integrating the complete Wildpedia application, the encyclopedia router and React component should be added to the shared backend and frontend rather than replacing other team members' modules.

Authentication, favorites, scan history and AI identification are implemented separately by their respective team members.

The AI identification module should match its predicted animal class with the corresponding `common_name` stored in the `species` table.

## 13. Security and Data Handling

- Database credentials are stored in a local `.env` file.
- Personal passwords must not be included in shared project files.
- SQL queries use parameterized inputs to reduce SQL injection risks.
- Database access is handled through the backend.
- PostgreSQL is not directly accessed by the frontend.
- Local development servers use HTTP. The deployed system should use HTTPS according to the project requirements.
- Authentication and authorization are required when integrating private user-related functionality.

## 14. Limitations and Final Review

- Some AI model classes represent broad animal groups rather than individual scientific species.
- Conservation classifications may vary between species and geographical regions.
- Risk levels represent preliminary educational classifications and should not be interpreted as definitive assessments of animal safety.
- Remaining scientific information and safety guidance require final verification.
- Dataset photograph reuse permissions must be confirmed before public distribution.
- Safety guidance is provided for educational purposes and is not a substitute for professional medical advice.
- Final integration testing with the remaining Wildpedia modules is required before submission.

## 15. References

- Wildpedia Software Requirements Specification (SRS).
- Wildpedia Software Project Management Plan (SPMP).
- Wildpedia Final Software Design Description (SDD).
- IUCN Red List of Threatened Species: https://www.iucnredlist.org/
- PostgreSQL Documentation: https://www.postgresql.org/docs/
- FastAPI Documentation: https://fastapi.tiangolo.com/
- SQLAlchemy Documentation: https://docs.sqlalchemy.org/
- React Documentation: https://react.dev/
- Tailwind CSS Documentation: https://tailwindcss.com/docs/
- Vite Documentation: https://vite.dev/

---

Wildpedia – AI-Powered Animal Identification and Information System

CSC 305 – Software Engineering

Imam Abdulrahman Bin Faisal University

Semester 1 – 2026/2027

Module: Database & Animal Encyclopedia