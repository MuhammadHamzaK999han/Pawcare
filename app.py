import sqlite3
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder="static")
app.config["DB"] = "pawcare.db"


def get_db():
    conn = sqlite3.connect(app.config["DB"])
    conn.row_factory = sqlite3.Row          # rows behave like dictionaries
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            species TEXT NOT NULL,
            owner_name TEXT NOT NULL,
            owner_phone TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_id INTEGER NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            reason TEXT,
            UNIQUE(date, time)
        );
    """)
    conn.commit()
    conn.close()


def validate_pet(data):
    """Return an error message, or None if the data is valid."""
    for field in ["name", "species", "owner_name", "owner_phone"]:
        if not str(data.get(field, "")).strip():
            return f"{field} is required"
    if not str(data["owner_phone"]).replace(" ", "").isdigit():
        return "owner_phone must contain only numbers"
    return None


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


# READ all pets (optional search by pet or owner name)
@app.route("/api/pets", methods=["GET"])
def list_pets():
    search = request.args.get("search", "")
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM pets WHERE name LIKE ? OR owner_name LIKE ? ORDER BY name",
        (f"%{search}%", f"%{search}%"),
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


# READ one pet
@app.route("/api/pets/<int:pet_id>", methods=["GET"])
def get_pet(pet_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM pets WHERE id = ?", (pet_id,)).fetchone()
    conn.close()
    if row is None:
        return jsonify({"error": "Pet not found"}), 404
    return jsonify(dict(row))


# CREATE a pet
@app.route("/api/pets", methods=["POST"])
def create_pet():
    data = request.get_json() or {}
    error = validate_pet(data)
    if error:
        return jsonify({"error": error}), 400
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO pets (name, species, owner_name, owner_phone) VALUES (?, ?, ?, ?)",
        (data["name"], data["species"], data["owner_name"], data["owner_phone"]),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return jsonify({"id": new_id, **data}), 201


# UPDATE a pet
@app.route("/api/pets/<int:pet_id>", methods=["PUT"])
def update_pet(pet_id):
    data = request.get_json() or {}
    error = validate_pet(data)
    if error:
        return jsonify({"error": error}), 400
    conn = get_db()
    cur = conn.execute(
        "UPDATE pets SET name=?, species=?, owner_name=?, owner_phone=? WHERE id=?",
        (data["name"], data["species"], data["owner_name"], data["owner_phone"], pet_id),
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({"error": "Pet not found"}), 404
    return jsonify({"id": pet_id, **data})


# DELETE a pet (its appointments are removed too, by ON DELETE CASCADE)
@app.route("/api/pets/<int:pet_id>", methods=["DELETE"])
def delete_pet(pet_id):
    conn = get_db()
    cur = conn.execute("DELETE FROM pets WHERE id = ?", (pet_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({"error": "Pet not found"}), 404
    return jsonify({"message": "Pet deleted"})


from datetime import datetime


def validate_appointment(data):
    """Return an error message, or None if the data is valid."""
    for field in ["pet_id", "date", "time"]:
        if not str(data.get(field, "")).strip():
            return f"{field} is required"
    try:
        datetime.strptime(data["date"], "%Y-%m-%d")
    except ValueError:
        return "date must be in YYYY-MM-DD format"
    try:
        datetime.strptime(data["time"], "%H:%M")
    except ValueError:
        return "time must be in HH:MM format"
    return None


# READ all appointments (with the pet's name)
@app.route("/api/appointments", methods=["GET"])
def list_appointments():
    conn = get_db()
    rows = conn.execute("""
        SELECT a.id, a.pet_id, p.name AS pet_name, a.date, a.time, a.reason
        FROM appointments a JOIN pets p ON a.pet_id = p.id
        ORDER BY a.date, a.time
    """).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


# CREATE an appointment (stops double booking)
@app.route("/api/appointments", methods=["POST"])
def create_appointment():
    data = request.get_json() or {}
    error = validate_appointment(data)
    if error:
        return jsonify({"error": error}), 400
    conn = get_db()
    pet = conn.execute("SELECT id FROM pets WHERE id = ?", (data["pet_id"],)).fetchone()
    if pet is None:
        conn.close()
        return jsonify({"error": "Pet not found"}), 404
    try:
        cur = conn.execute(
            "INSERT INTO appointments (pet_id, date, time, reason) VALUES (?, ?, ?, ?)",
            (data["pet_id"], data["date"], data["time"], data.get("reason", "")),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "This time slot is already booked"}), 409
    new_id = cur.lastrowid
    conn.close()
    return jsonify({"id": new_id, **data}), 201


# UPDATE an appointment
@app.route("/api/appointments/<int:appt_id>", methods=["PUT"])
def update_appointment(appt_id):
    data = request.get_json() or {}
    error = validate_appointment(data)
    if error:
        return jsonify({"error": error}), 400
    conn = get_db()
    try:
        cur = conn.execute(
            "UPDATE appointments SET pet_id=?, date=?, time=?, reason=? WHERE id=?",
            (data["pet_id"], data["date"], data["time"], data.get("reason", ""), appt_id),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "This time slot is already booked"}), 409
    conn.close()
    if cur.rowcount == 0:
        return jsonify({"error": "Appointment not found"}), 404
    return jsonify({"id": appt_id, **data})


# DELETE an appointment
@app.route("/api/appointments/<int:appt_id>", methods=["DELETE"])
def delete_appointment(appt_id):
    conn = get_db()
    cur = conn.execute("DELETE FROM appointments WHERE id = ?", (appt_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({"error": "Appointment not found"}), 404
    return jsonify({"message": "Appointment deleted"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)