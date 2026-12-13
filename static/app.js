const API = "/api";

// Show a success or error message on the page
function showMessage(text, isError = false) {
  const msg = document.getElementById("message");
  msg.textContent = text;
  msg.style.color = isError ? "red" : "green";
}

// Send a request to the API and return the JSON response
async function callApi(url, method = "GET", body = null) {
  const options = { method, headers: { "Content-Type": "application/json" } };
  if (body) options.body = JSON.stringify(body);
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Something went wrong");
  return data;
}

// ---------- PETS ----------

async function loadPets() {
  const search = document.getElementById("search").value;
  const pets = await callApi(`${API}/pets?search=${encodeURIComponent(search)}`);

  const table = document.getElementById("pets-table");
  table.innerHTML = "";
  const select = document.getElementById("appt-pet");
  select.innerHTML = "";

  pets.forEach((pet) => {
    const row = table.insertRow();
    [pet.id, pet.name, pet.species, pet.owner_name, pet.owner_phone].forEach((value) => {
      row.insertCell().textContent = value;
    });
    const actions = row.insertCell();

    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.onclick = () => fillPetForm(pet);
    actions.appendChild(editBtn);

    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "Delete";
    deleteBtn.onclick = () => deletePet(pet.id);
    actions.appendChild(deleteBtn);

    // Also add the pet to the appointment dropdown
    const option = document.createElement("option");
    option.value = pet.id;
    option.textContent = `${pet.name} (${pet.owner_name})`;
    select.appendChild(option);
  });

  // Change (a): use the same pet list for the vaccination dropdown
  document.getElementById("vacc-pet").innerHTML = select.innerHTML;
}

function fillPetForm(pet) {
  document.getElementById("pet-id").value = pet.id;
  document.getElementById("pet-name").value = pet.name;
  document.getElementById("pet-species").value = pet.species;
  document.getElementById("owner-name").value = pet.owner_name;
  document.getElementById("owner-phone").value = pet.owner_phone;
}

function clearPetForm() {
  ["pet-id", "pet-name", "pet-species", "owner-name", "owner-phone"].forEach((id) => {
    document.getElementById(id).value = "";
  });
}

async function savePet() {
  const id = document.getElementById("pet-id").value;
  const pet = {
    name: document.getElementById("pet-name").value,
    species: document.getElementById("pet-species").value,
    owner_name: document.getElementById("owner-name").value,
    owner_phone: document.getElementById("owner-phone").value,
  };
  try {
    if (id) {
      await callApi(`${API}/pets/${id}`, "PUT", pet);   // update
      showMessage("Pet updated");
    } else {
      await callApi(`${API}/pets`, "POST", pet);        // create
      showMessage("Pet added");
    }
    clearPetForm();
    loadPets();
  } catch (err) {
    showMessage(err.message, true);
  }
}

async function deletePet(id) {
  try {
    await callApi(`${API}/pets/${id}`, "DELETE");
    showMessage("Pet deleted");
    loadPets();
    loadAppointments();
    loadVaccinations();   // Change (b): the pet's vaccinations are deleted too
  } catch (err) {
    showMessage(err.message, true);
  }
}

// ---------- APPOINTMENTS ----------

async function loadAppointments() {
  const appts = await callApi(`${API}/appointments`);
  const table = document.getElementById("appts-table");
  table.innerHTML = "";

  appts.forEach((a) => {
    const row = table.insertRow();
    [a.id, a.pet_name, a.date, a.time, a.reason].forEach((value) => {
      row.insertCell().textContent = value;
    });
    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "Cancel";
    deleteBtn.onclick = () => deleteAppointment(a.id);
    row.insertCell().appendChild(deleteBtn);
  });
}

async function saveAppointment() {
  const appt = {
    pet_id: document.getElementById("appt-pet").value,
    date: document.getElementById("appt-date").value,
    time: document.getElementById("appt-time").value,
    reason: document.getElementById("appt-reason").value,
  };
  try {
    await callApi(`${API}/appointments`, "POST", appt);
    showMessage("Appointment booked");
    loadAppointments();
  } catch (err) {
    showMessage(err.message, true);   // e.g. "This time slot is already booked"
  }
}

async function deleteAppointment(id) {
  try {
    await callApi(`${API}/appointments/${id}`, "DELETE");
    showMessage("Appointment cancelled");
    loadAppointments();
  } catch (err) {
    showMessage(err.message, true);
  }
}

// ---------- VACCINATIONS ----------   (Change (c))

async function loadVaccinations() {
  const vaccs = await callApi(`${API}/vaccinations`);
  const table = document.getElementById("vaccs-table");
  table.innerHTML = "";

  vaccs.forEach((v) => {
    const row = table.insertRow();
    [v.id, v.pet_name, v.vaccine, v.date_given, v.next_due].forEach((value) => {
      row.insertCell().textContent = value;
    });
    const statusCell = row.insertCell();
    statusCell.textContent = v.status;
    if (v.status === "Overdue") statusCell.style.color = "red";
    if (v.status === "Due Soon") statusCell.style.color = "orange";

    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "Delete";
    deleteBtn.onclick = () => deleteVaccination(v.id);
    row.insertCell().appendChild(deleteBtn);
  });
}

async function saveVaccination() {
  const vacc = {
    pet_id: document.getElementById("vacc-pet").value,
    vaccine: document.getElementById("vacc-name").value,
    date_given: document.getElementById("vacc-date").value,
    interval_days: document.getElementById("vacc-interval").value,
  };
  try {
    const result = await callApi(`${API}/vaccinations`, "POST", vacc);
    showMessage(`Vaccination added. Next due: ${result.next_due}`);
    loadVaccinations();
  } catch (err) {
    showMessage(err.message, true);
  }
}

async function deleteVaccination(id) {
  try {
    await callApi(`${API}/vaccinations/${id}`, "DELETE");
    showMessage("Vaccination deleted");
    loadVaccinations();
  } catch (err) {
    showMessage(err.message, true);
  }
}

// ---------- START ----------

document.getElementById("save-pet").onclick = savePet;
document.getElementById("clear-pet").onclick = clearPetForm;
document.getElementById("search-btn").onclick = loadPets;
document.getElementById("save-appt").onclick = saveAppointment;
document.getElementById("save-vacc").onclick = saveVaccination;   // Change (d)

loadPets();
loadAppointments();
loadVaccinations();                                                // Change (d)