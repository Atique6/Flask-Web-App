# HomeGrid — Final SQLite Version

This is the final SQLite course-project version of HomeGrid. It is intentionally built to reflect the uploaded EERD, relational model, SQL work, and Report 3 functionality while remaining simple enough to understand and demonstrate.

## Technology stack

- Frontend: HTML, CSS, Bootstrap, Jinja
- Backend / framework: Python + Flask
- ORM: Flask-SQLAlchemy
- Authentication: Flask-Login
- Database engine: SQLite

No MySQL server, Docker, or MongoDB is required.

## Open directly in VS Code

1. Unzip the project.
2. Open VS Code.
3. Choose **File → Open Folder**.
4. Select `HomeGrid_SQLite_Final`.

Or from Terminal:

```bash
cd HomeGrid_SQLite_Final
code .
```

## First-time setup on macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python seed.py
python main.py
```

Open:

`http://127.0.0.1:5001`

SQLite will create the working database automatically under Flask's `instance` folder as `homegrid.db`.

## Demo accounts

All demo passwords are `password123`.

- Buyer customer: `customer@homegrid.ca`
- Seller customer: `seller@homegrid.ca`
- Buyer + Seller customer: `both@homegrid.ca`
- Realtor: `realtor@homegrid.ca`
- Second Realtor: `realtor2@homegrid.ca`

## Important seed warning

`python seed.py` deletes and recreates all demo tables/data. Use it only when you want a fresh demonstration database.

Once you have entered data you want to keep, start the app with only:

```bash
python main.py
```

## Files related to the database design

- `website/models.py` — actual SQLite / SQLAlchemy application model
- `schema_sqlite.sql` — readable SQLite DDL showing the final table structure
- `schema_original_mysql.sql` — your partner's original SQL file, preserved unchanged
- `DOCUMENTATION_COVERAGE.md` — maps the original documentation to the final implementation

## Why the SQLite schema has a few extra fields

The project documentation describes the real-estate data model but does not define fields needed by a working website, such as passwords and property images. The final application therefore adds a few presentation/authentication fields while retaining the original entities and relationships.

## Main workflows to demonstrate

### Customer

1. Sign in as `customer@homegrid.ca`.
2. Browse and filter properties.
3. View property details and purchase history.
4. Browse/dismiss real estate agents.
5. Make or edit an offer.
6. View offers and purchases.

### Seller

1. Sign in as `seller@homegrid.ca` or `both@homegrid.ca`.
2. Add/edit owned property records.
3. View incoming offers.
4. Accept or reject offers.
5. Accepted offers create a purchase and transfer ownership.

### Realtor

1. Sign in as `realtor@homegrid.ca`.
2. Manage multiple clients.
3. Add/edit/review property records.
4. Create offers for Buyer clients.
5. Edit offers relevant to clients.
6. View purchases handled for represented customers.

## Notes

The final version uses SQLite intentionally. It does not require the original MySQL schema to run. The original schema is preserved for comparison and course documentation.
