# Attributions and Acknowledgement of Assistance

All resources and assistance used in this project are listed below, as required by the assignment brief.

## Generative AI
**Tool:** Claude (Anthropic)

**Used for:**
- Planning the project structure (Flask REST API, SQLite database, JavaScript frontend using fetch)
- Code examples for the pets and appointments API, including validation and the double-booking check
- Code examples for the vaccinations feature (next due date calculation and Overdue / Due Soon / Up to date status) and its tests
- Code examples for the JavaScript frontend (fetch API calls and DOM updates)
- Designing the unit tests and the integration test
- Drafting the README documentation
- Step-by-step guidance on Git and GitHub commands

All code was typed, run, tested, understood and committed step by step by me.

## My Own Work
I carried out the following steps myself, one at a time:
- Chose the organisation (Village Vets) and defined the requirements of the system
- Set up the project on my laptop: created the project folder, the Python virtual
  environment (venv) and installed Flask and pytest
- Created the folder structure (static/, tests/) and all project files
- Added the code to each file step by step (backend, frontend, tests), using the
  GenAI examples listed above as a guide
- Ran the app after each step and checked every feature in the browser
  (add, edit, search and delete pets; book and cancel appointments; add vaccinations)
- Ran the tests with pytest and confirmed that all 15 tests pass
- Found and fixed problems during development (for example, a file created in the
  wrong folder, and restoring the README after an accidental overwrite)
- Made the Git commits and pushed them to GitHub, one commit for each feature
- Added the cover sheet and completed the README documentation
- Set the project up again on a second computer (installed Python, created a new
  venv, installed requirements and ran the app)

## Human Assistance
- None

## Libraries and Frameworks
| Resource | How it was used | Licence |
|---|---|---|
| Flask – https://flask.palletsprojects.com | Web framework for the REST API | BSD-3-Clause |
| pytest – https://pytest.org | Unit and integration testing | MIT |
| SQLite (Python built-in sqlite3 module) | Database | Public domain / PSF |

## References
- MDN Web Docs – Fetch API and DOM methods: https://developer.mozilla.org
- Village Vets (chosen organisation): https://www.villagevets.ie
- Vetstoria – How Village Vets scaled online booking across 35 locations: https://www.vetstoria.com/customer-stories/how-village-vets-scaled-online-booking-adoption-across-35-locations/