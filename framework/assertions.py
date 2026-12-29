"""Reusable assertion helpers.

These raise AssertionError with defect-report-friendly messages: what was
expected, what was actually returned, and enough context to log a defect
without re-running the test.
"""


def assert_status(resp, expected):
    assert resp.status_code == expected, (
        f"DEFECT: expected HTTP {expected}, got {resp.status_code}. "
        f"Response body: {resp.text[:300]}"
    )


def assert_json_keys(obj, keys, context="response"):
    assert isinstance(obj, dict), f"DEFECT: {context} is not a JSON object: {obj!r}"
    missing = [k for k in keys if k not in obj]
    assert not missing, f"DEFECT: {context} missing key(s) {missing}; got {obj}"


def assert_field(obj, field, expected, context="response"):
    assert_json_keys(obj, [field], context)
    actual = obj[field]
    assert actual == expected, (
        f"DEFECT: {context} field '{field}' expected {expected!r}, got {actual!r}"
    )


def assert_error_response(resp, expected_status):
    """Error responses must carry a human-readable 'error' message."""
    assert_status(resp, expected_status)
    assert_json_keys(resp.json, ["error"], context="error response")
    assert isinstance(resp.json["error"], str) and resp.json["error"], (
        f"DEFECT: error message missing or empty in {resp.json}"
    )


def assert_device_schema(device, context="device"):
    assert_json_keys(
        device,
        ["id", "name", "model", "firmware", "status", "zone"],
        context=context,
    )
    assert isinstance(device["id"], int), (
        f"DEFECT: {context} id should be int, got {type(device['id'])}"
    )
    assert device["status"] in ("armed", "disarmed"), (
        f"DEFECT: {context} has invalid status {device['status']!r}"
    )
    parts = str(device["firmware"]).split(".")
    assert len(parts) == 3 and all(p.isdigit() for p in parts), (
        f"DEFECT: {context} firmware not in x.y.z format: {device['firmware']!r}"
    )
