import os
import sys
import tempfile
import pytest

# Let the tests import app.py from the parent folder
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, init_db, vaccination_status

PET = {"name": "Bruno", "species": "Dog", "owner_name": "Sara", "owner_phone": "0851234567"}


@pytest.fixture
def client():
    """Give each test a fresh, empty test database."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    app.config["DB"] = path
    app.config["TESTING"] = True
    init_db()
    with app.test_client() as test_client:
        yield test_client
    os.remove(path)


def add_pet(client):
    return client.post("/api/pets", json=PET).get_json()["id"]


# ---------- Unit tests: Pets CRUD ----------

def test_create_pet(client):
    response = client.post("/api/pets", json=PET)
    assert response.status_code == 201
    assert response.get_json()["name"] == "Bruno"


def test_read_pets(client):
    add_pet(client)
    pets = client.get("/api/pets").get_json()
    assert len(pets) == 1
    assert pets[0]["owner_name"] == "Sara"


def test_search_pets(client):
    add_pet(client)
    assert len(client.get("/api/pets?search=Sara").get_json()) == 1
    assert len(client.get("/api/pets?search=Nobody").get_json()) == 0


def test_update_pet(client):
    pet_id = add_pet(client)
    updated = {**PET, "name": "Max"}
    response = client.put(f"/api/pets/{pet_id}", json=updated)
    assert response.status_code == 200
    assert client.get(f"/api/pets/{pet_id}").get_json()["name"] == "Max"


def test_delete_pet(client):
    pet_id = add_pet(client)
    assert client.delete(f"/api/pets/{pet_id}").status_code == 200
    assert client.get(f"/api/pets/{pet_id}").status_code == 404


def test_create_pet_without_name_fails(client):
    response = client.post("/api/pets", json={**PET, "name": ""})
    assert response.status_code == 400
    assert response.get_json()["error"] == "name is required"


def test_phone_must_be_numbers(client):
    response = client.post("/api/pets", json={**PET, "owner_phone": "abc"})
    assert response.status_code == 400


# ---------- Unit tests: Appointments ----------

def test_create_appointment(client):
    pet_id = add_pet(client)
    appt = {"pet_id": pet_id, "date": "2026-12-16", "time": "10:30", "reason": "Vaccination"}
    assert client.post("/api/appointments", json=appt).status_code == 201


def test_double_booking_is_rejected(client):
    pet_id = add_pet(client)
    appt = {"pet_id": pet_id, "date": "2026-12-16", "time": "10:30"}
    client.post("/api/appointments", json=appt)
    response = client.post("/api/appointments", json=appt)
    assert response.status_code == 409
    assert response.get_json()["error"] == "This time slot is already booked"


def test_invalid_date_is_rejected(client):
    pet_id = add_pet(client)
    appt = {"pet_id": pet_id, "date": "16-12-2026", "time": "10:30"}
    assert client.post("/api/appointments", json=appt).status_code == 400


def test_delete_appointment(client):
    pet_id = add_pet(client)
    appt_id = client.post("/api/appointments",
                          json={"pet_id": pet_id, "date": "2026-12-16", "time": "10:30"}).get_json()["id"]
    assert client.delete(f"/api/appointments/{appt_id}").status_code == 200
    assert client.get("/api/appointments").get_json() == []

# ---------- Unit tests: Vaccinations ----------

def test_create_vaccination_calculates_next_due(client):
    pet_id = add_pet(client)
    vacc = {"pet_id": pet_id, "vaccine": "Rabies", "date_given": "2026-01-01", "interval_days": 365}
    response = client.post("/api/vaccinations", json=vacc)
    assert response.status_code == 201
    assert response.get_json()["next_due"] == "2027-01-01"


def test_vaccination_status():
    from datetime import date
    today = date(2026, 12, 13)
    assert vaccination_status("2026-12-01", today) == "Overdue"
    assert vaccination_status("2026-12-20", today) == "Due Soon"
    assert vaccination_status("2027-06-01", today) == "Up to date"


def test_future_vaccination_date_is_rejected(client):
    pet_id = add_pet(client)
    vacc = {"pet_id": pet_id, "vaccine": "Rabies", "date_given": "2099-01-01", "interval_days": 365}
    assert client.post("/api/vaccinations", json=vacc).status_code == 400

# ---------- Integration test: frontend + backend ----------

def test_frontend_and_backend_work_together(client):
    # 1. The backend serves the frontend page and its JavaScript
    page = client.get("/")
    assert page.status_code == 200
    assert b"PawCare" in page.data
    assert b"/static/app.js" in page.data
    script = client.get("/static/app.js")
    assert script.status_code == 200
    assert b"fetch(" in script.data

    # 2. The same API calls the frontend makes: add a pet, book, then list
    pet_id = client.post("/api/pets", json=PET).get_json()["id"]
    client.post("/api/appointments",
                json={"pet_id": pet_id, "date": "2026-12-16", "time": "10:30", "reason": "Check-up"})
    appointments = client.get("/api/appointments").get_json()

    # 3. The data comes back joined, ready for the frontend table
    assert appointments[0]["pet_name"] == "Bruno"