# Ski Testing App

Flask + PostgreSQL web application for recording ski testing sessions and ranking ski performance.
Implements full CRUD functionality (Create, Read, Update, Delete).

## Features

* Add new skis to the database
* Record ski testing sessions with weather and snow conditions
* Rank skis for each test
* View detailed test results
* Edit and delete skis or test sessions

## Tech Stack

* Python
* Flask
* PostgreSQL
* psycopg2
* HTML / CSS

## Database Structure

The database contains four tables:

* **Skis** – information about skis
* **Tests** – test session conditions (temperature, humidity, location, etc.)
* **Snow_types** – predefined snow types
* **Test_results** – ranking results linking skis to tests

An ER diagram of the schema is included in the repository.

## Running the Project

1. Create a PostgreSQL database

2. Run the SQL schema

```
psql -d skitest_db -f schema.sql
```

3. Install dependencies

```
pip install flask psycopg2
```

4. Start the application

```
python ski_testing_app.py
```

5. Open in browser

```
http://localhost:5001
```


