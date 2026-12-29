"""Data-driven test cases for device creation.

Each entry is (payload, expected_status, description). The same data set
drives both the happy-path functional tests and the negative regression
tests, mirroring how a test-case management tool would feed a suite.
"""

VALID_DEVICE = {
    "name": "Smoke Sensor",
    "model": "SM-300",
    "firmware": "1.0.0",
    "zone": "Hallway",
}

CREATE_CASES = [
    # payload, expected status, description
    (VALID_DEVICE, 201, "valid device is created"),
    ({**VALID_DEVICE, "name": "Glass Break Sensor", "status": "armed"},
     201, "valid device created already armed"),
    ({"model": "SM-300", "firmware": "1.0.0", "zone": "Hallway"},
     400, "missing required field 'name' is rejected"),
    ({"name": "Smoke Sensor", "firmware": "1.0.0", "zone": "Hallway"},
     400, "missing required field 'model' is rejected"),
    ({**VALID_DEVICE, "status": "online"},
     400, "invalid status value is rejected"),
    ({**VALID_DEVICE, "firmware": "v1.0"},
     400, "malformed firmware version is rejected"),
    ({}, 400, "empty payload is rejected"),
]

UPDATE_CASES = [
    ({"zone": "Kitchen"}, "zone", "Kitchen"),
    ({"firmware": "2.0.0"}, "firmware", "2.0.0"),
    ({"name": "Renamed Sensor"}, "name", "Renamed Sensor"),
]
