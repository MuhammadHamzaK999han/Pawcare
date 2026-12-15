# Assignment Cover Sheet

**Dublin Business School**

| | |
|---|---|
| **Student Name and Number (as per student card):** | Muhammad Hamza Khan – 20099367 |
| **Programme:** |  MSc in Information Systems and Computing  |
| **Lecturer Name:** |  Paul Laird |
| **Module/Subject Title:** | B9IS123 Programming for Information Systems |
| **Assignment Title:** | PawCare – Information System Proof of Concept for Village Vets |

**By submitting this assignment, I am confirming that:**
- This assignment is all my own work;
- Any sources used have been referenced;
- I have followed the Generative AI instructions/scale set out in the Assignment Brief;
- I have read the College rules regarding academic integrity in the QAH Part B Section 3, and the Generative AI Guidelines, and understand that penalties will be applied accordingly if work is found not to be my/our own;
- I understand that all work submitted may be code-matched to show any similarities with other work.

---

# PawCare – Appointment Information System for Village Vets

PawCare is a proof-of-concept information system for a veterinary clinic. It is a simplified version of the online booking system used by **Village Vets**, an Irish veterinary group. It is built with a **Python Flask REST API**, an **SQLite** database and a **JavaScript frontend** that calls the API with `fetch()` (no post-and-refresh).

Module: B9IS123 Programming for Information Systems – Dublin Business School

---

## 1. Chosen Organisation

**Village Vets** is a family-owned Irish veterinary group, founded in 1980, with clinics across Dublin, Meath and other counties (for example Stillorgan, Dundrum, Bray, Ashbourne and Dunshaughlin).

**Why this organisation:** Village Vets already lets pet owners book appointments online through Vetstoria, an online booking platform that syncs with the clinic's management system. This makes it a good real-world model for a small appointment information system. PawCare uses **simulated data only**, not real Village Vets data.

---

## 2. Requirements of the Full Information System

### 2.1 Users
| User | What they can do |
|---|---|
| Clinic staff (receptionist) | Register pets and owners, book, change and cancel appointments, search records |
| Vet | View appointments and pet records, add visit notes and vaccinations |
| Administrator | Manage staff accounts, clinic opening hours and reports |
| Pet owner (future) | Book appointments online and receive reminders |

### 2.2 Data Requirements
| Entity | Main fields |
|---|---|
| Pet | id, name, species, owner name, owner phone |
| Appointment | id, pet id, date, time, reason |
| Vaccination | id, pet id, vaccine, date given, interval (days), next due date |
| Visit record (future) | id, pet id, date, notes, treatment |
| User (future) | id, username, password hash, role |

Relationships: one pet can have many appointments and many vaccinations (one-to-many, linked by `pet_id`).

### 2.3 Functional Requirements
- **CRUD** for pets and appointments; create, read and delete for vaccinations
- **Search** pets by pet name or owner name
- **Sorting**: pets by name, appointments by date and time, vaccinations by next due date
- **Validation**: required fields, phone number must be digits, date `YYYY-MM-DD`, time `HH:MM`, vaccination date not in the future, interval greater than 0
- **Integrity**: no double booking of a time slot; deleting a pet also deletes its appointments and vaccinations; appointments and vaccinations must belong to an existing pet
- **Reporting**: vaccinations shown as Overdue, Due Soon or Up to date; monthly appointment reports (future)
- **Security (future)**: staff login with roles

### 2.4 Proof of Concept Scope
| Requirement | Status |
|---|---|
| Pets CRUD | ✅ Implemented |
| Appointments CRUD (API) | ✅ Implemented |
| Search and sorting | ✅ Implemented |
| Validation and error messages | ✅ Implemented |
| Double-booking prevention | ✅ Implemented |
| Cascade delete (data integrity) | ✅ Implemented |
| Unit and integration tests | ✅ Implemented |
| Vaccinations with automatic next due date and Overdue / Due Soon / Up to date status | ✅ Implemented |
| Visit records, login, monthly reports | Future work |

---

## 3. Architecture

```
Browser (index.html + app.js)
        │  fetch() – JSON
        ▼
Flask REST API (app.py)
        │  SQL (parameterised queries)
        ▼
SQLite database (pawcare.db)
```

- The frontend is a single HTML page. JavaScript sends requests with `fetch()` and updates the DOM (tables and messages) **without reloading the page**.
- The backend returns **JSON only**. It does not use server-side templates.
- SQL queries use `?` placeholders to prevent SQL injection.
- The frontend uses `textContent` to display data, so user input is not run as HTML.

---

## 4. API Endpoints

| Method | Endpoint | Purpose | Success | Errors |
|---|---|---|---|---|
| GET | `/api/pets?search=` | List or search pets | 200 | – |
| GET | `/api/pets/<id>` | Get one pet | 200 | 404 |
| POST | `/api/pets` | Create a pet | 201 | 400 |
| PUT | `/api/pets/<id>` | Update a pet | 200 | 400, 404 |
| DELETE | `/api/pets/<id>` | Delete a pet and its appointments and vaccinations | 200 | 404 |
| GET | `/api/appointments` | List appointments with pet names | 200 | – |
| POST | `/api/appointments` | Book an appointment | 201 | 400, 404, 409 (slot already booked) |
| PUT | `/api/appointments/<id>` | Update an appointment | 200 | 400, 404, 409 |
| DELETE | `/api/appointments/<id>` | Cancel an appointment | 200 | 404 |
| GET | `/api/vaccinations` | List vaccinations with status, soonest due first | 200 | – |
| POST | `/api/vaccinations` | Add a vaccination and calculate the next due date | 201 | 400, 404 |
| DELETE | `/api/vaccinations/<id>` | Delete a vaccination | 200 | 404 |

---

## 5. How to Run

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Then open **http://localhost:5000** in a browser.

---

## 6. Testing

Run all tests with:
```
pytest -v
```

**Unit tests (14):** create, read, search, update and delete pets; validation of name and phone; create and delete appointments; double-booking rejection; invalid date rejection; vaccination next due date calculation; vaccination status (Overdue, Due Soon, Up to date); future vaccination date rejection.

**Integration test (1):** `test_frontend_and_backend_work_together` checks that the backend serves the frontend page and its JavaScript, then runs the same API calls the frontend makes (add a pet, book an appointment, list appointments) and checks the joined result.

Result: **15 passed**.

Each test uses a new temporary database, so real data is not affected.

---

## 7. Future Improvements
- Visit history with notes and treatment
- Staff login with roles
- Public holidays API warning when booking
- Monthly reports
- Deployment to Azure

---

## 8. Attributions

| Resource | How it was used | Licence |
|---|---|---|
| Flask (Pallets) | Web framework for the REST API | BSD-3-Clause |
| pytest | Unit and integration testing | MIT |
| SQLite / Python `sqlite3` | Database | Public domain / PSF |
| MDN Web Docs | Reference for `fetch()` and DOM methods | – |
| Vetstoria customer story and Village Vets website | Information about the chosen organisation | – |
| Claude (Anthropic, GenAI) | Assistance with project structure, code examples and explanations, test design and documentation. All code was added, run, tested, understood and committed step by step by me.  | – |

Full details of AI assistance are in `ATTRIBUTIONS.md`.
