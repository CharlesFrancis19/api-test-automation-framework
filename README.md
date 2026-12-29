# API Test Automation Framework

A Pytest-based REST API test automation framework, built to demonstrate
end-to-end API quality engineering: functional and regression suites,
data-driven test cases, schema and content assertions, and defect-style
failure reporting.

The suite tests a small **device/product API** (security devices:
keypads, PIR sensors, door contacts) — the kind of internal product API
a QA engineer would verify against a staging environment.

## Highlights

- **Layered structure** — `config/` (environment settings), `framework/`
  (API client wrapper + reusable assertion helpers), `data/` (test data),
  `tests/` (test modules), `reports/` (generated defect reports).
- **Offline test target** — `stub_service/` is a dependency-free stub of
  the device API (Python `http.server`). Pytest starts it automatically
  on an ephemeral port, so the whole suite runs anywhere with no setup.
- **Data-driven cases** — device creation/validation cases live in
  `data/test_data.py` and run through `pytest.mark.parametrize`,
  including negative cases (missing fields, bad status, bad firmware
  format) with the expected HTTP result per case.
- **Markers** — `functional`, `regression` and `smoke` suites can be run
  independently, e.g. smoke on every commit, full regression nightly.
- **Defect reporting** — every failure is written to
  `reports/defects.md` in a defect format (test, timestamp, expected vs
  actual) ready to raise in a tracker such as Jira.
- **Postman collection** — `postman/Device_API.postman_collection.json`
  mirrors the automated suite for manual/exploratory testing of the
  same API.

## Test results

Verified locally (Python 3.12, pytest 9):

```
28 passed
  - 17 functional (health, listing, CRUD, data-driven create/update)
  - 11 regression (404 handling, validation, state transitions, id reuse)
```

## Running the tests

```bash
pip install -r requirements.txt
python -m pytest            # full suite (starts the stub automatically)
python -m pytest -m smoke   # smoke only
python -m pytest -m regression
```

To run against a different environment instead of the stub:

```bash
API_BASE_URL=https://staging.example.com python -m pytest
```

Run the stub standalone (e.g. for the Postman collection):

```bash
python -m stub_service.app   # http://127.0.0.1:8765
```

## API under test

| Endpoint | Description |
|---|---|
| `GET /health` | Service health |
| `GET /devices` | List devices |
| `GET /devices/{id}` | Get one device |
| `POST /devices` | Create device (validated) |
| `PUT /devices/{id}` | Update device fields |
| `DELETE /devices/{id}` | Delete device |
| `POST /devices/{id}/arm` / `/disarm` | Change device state |
| `GET /devices/{id}/readings` | Battery / signal / temperature readings |
