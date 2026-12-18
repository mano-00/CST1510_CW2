# Repository Explorer

A CST1510 CW2 application for exploring a saved dataset of GitHub repositories from the Python organisation.

[Open the deployed app](https://cst1510cw2-dfpuxgevt4k8wifw4gzz3t.streamlit.app/)

## Features

- Registration and login using bcrypt password hashes.
- Protected Data, Dashboard and Manage pages.
- Repository search and sorting.
- Dashboard filters, summary metrics, charts and top repositories.
- Add, edit and delete repository records.
- Validation for blank names, negative or fractional counts, and invalid archived values.
- Automatic database setup on first use.

## Data source

`fetch_data.py` requests up to 100 repositories from:

https://api.github.com/orgs/python/repos

It selects repository fields, renames columns, fills missing languages with `Unknown`, removes rows missing required values, and saves `DATA/raw.csv`.

The application uses this saved snapshot rather than requesting live GitHub data on every page visit. It does not fetch subsequent API pages, so the dataset is not necessarily the organisation’s complete repository list.

## Run locally

Python 3.13 was used for local development and testing.

From a terminal:

```powershell
git clone https://github.com/mano-00/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run main.py
```

Open the local address printed in the terminal. Register an account, log in, and use the sidebar to navigate.

The home page creates the users table and loads the CSV if the records table does not exist. Existing records are preserved during subsequent startup calls.

## Optional data refresh

Fetch another GitHub snapshot:

```powershell
.\.venv\Scripts\python.exe fetch_data.py
```

To replace the database records with the CSV:

```powershell
.\.venv\Scripts\python.exe load_data.py
```

**Running `load_data.py` replaces the records table and removes changes previously made through Manage.** It also supports migrating the earlier local `DATA/users.txt` file when present.

## Project structure

```text
app_model/
    analysis.py       RepositoryAnalysis class
    validation.py     RepositoryValidator class
    db.py             SQLite connection
    schema.py         Users table definition
    users.py          Database authentication and user operations
    records.py        Repository queries and CRUD
    session.py        Login state and page protection
    startup.py        Initial database setup
DATA/
    raw.csv           Saved repository snapshot
pages/
    1_Data.py         Search and sorting
    2_Dashboard.py    Charts and analysis
    3_Manage.py       Add, edit and delete
tests/                Automated tests
main.py               Home, registration and login
fetch_data.py         API collection and cleaning
load_data.py          CSV loading and user migration
auth.py               Earlier file-based authentication stage
requirements.txt      Dependencies
```

## Classes

`RepositoryAnalysis` stores a repository table and provides repository totals, language counts and top repositories.

`RepositoryValidator` stores the numeric-field rules and validates individual fields or a supplied record before the Manage page saves changes.

## Testing

Run:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

The latest local run passed **28 test cases**, covering:

- Mocked API success, timeout and HTTP errors.
- Record creation, search, update and deletion.
- Fresh database setup and preservation of existing data.
- Password hashing, unique salts and authentication.
- Duplicate usernames, blank usernames and short passwords.
- A SQL-injection-style login attempt.
- Valid and invalid repository values.

Tests use temporary or in-memory databases. API tests replace network calls with mocks.

Manual checks also covered protected pages after logout, search, dashboard filters, CRUD and validation. Blank-name and negative-stars validation were checked on the deployed app.

## Security and limitations

Passwords are stored as bcrypt hashes. SQL values use placeholders, and record column names are checked against the table’s columns. Protected pages check login state before displaying their contents.

Local databases, user files, virtual environments and secrets are excluded through `.gitignore`. No API key is required for the current application.

This is a coursework demonstration. All registered users can manage the shared repository dataset; separate editing permissions are not implemented. Repository additions and updates are validated in both the Manage page and the database functions.

The deployed SQLite database is not intended as permanent storage. Accounts and edits may be lost if its local storage is reset. A production version would need durable storage, stronger access controls and further security testing.

## Acknowledgements

The application adapts the CST1510 Weeks 8–11 teaching scaffolds for API collection, bcrypt authentication, SQLite and Streamlit.

ChatGPT assisted with code adaptations, debugging, validation, automated tests, deployment guidance and documentation. This assistance should also be acknowledged in the submitted report according to the module’s requirements.