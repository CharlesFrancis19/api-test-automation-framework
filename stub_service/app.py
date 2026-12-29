"""Stub 'device/product' REST API used as the local test target.

Implemented with Python's standard library only (http.server) so the test
suite runs fully offline with no extra services to install. It models a
small security-device inventory API similar to the kind of internal
product APIs a QA engineer would test against a staging environment.

Run standalone:  python -m stub_service.app   (listens on 127.0.0.1:8765)
"""
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ---------------------------------------------------------------------------
# In-memory data store
# ---------------------------------------------------------------------------
_SEED_DEVICES = [
    {"id": 1, "name": "Entry Keypad", "model": "KP-200", "firmware": "2.4.1",
     "status": "disarmed", "zone": "Entry"},
    {"id": 2, "name": "PIR Motion Sensor", "model": "MS-110", "firmware": "1.9.0",
     "status": "disarmed", "zone": "Lounge"},
    {"id": 3, "name": "Door Contact", "model": "DC-050", "firmware": "3.1.2",
     "status": "armed", "zone": "Front Door"},
]

VALID_STATUSES = {"armed", "disarmed"}
REQUIRED_FIELDS = {"name", "model", "firmware", "zone"}


class DeviceStore:
    def __init__(self):
        self._lock = threading.Lock()
        self.reset()

    def reset(self):
        with self._lock:
            self._devices = {d["id"]: dict(d) for d in _SEED_DEVICES}
            self._next_id = max(self._devices) + 1

    def list(self):
        with self._lock:
            return [dict(d) for d in sorted(self._devices.values(),
                                            key=lambda d: d["id"])]

    def get(self, device_id):
        with self._lock:
            d = self._devices.get(device_id)
            return dict(d) if d else None

    def create(self, payload):
        with self._lock:
            device = {"id": self._next_id,
                      "name": payload["name"],
                      "model": payload["model"],
                      "firmware": payload["firmware"],
                      "status": payload.get("status", "disarmed"),
                      "zone": payload["zone"]}
            self._devices[device["id"]] = device
            self._next_id += 1
            return dict(device)

    def update(self, device_id, payload):
        with self._lock:
            if device_id not in self._devices:
                return None
            self._devices[device_id].update(payload)
            return dict(self._devices[device_id])

    def delete(self, device_id):
        with self._lock:
            return self._devices.pop(device_id, None) is not None

    def readings(self, device_id):
        device = self.get(device_id)
        if device is None:
            return None
        return {"device_id": device_id,
                "battery_percent": 87,
                "signal_strength_dbm": -61,
                "temperature_c": 21.5,
                "status": device["status"]}


STORE = DeviceStore()


def validate_payload(payload, partial=False):
    """Return an error string, or None if the payload is acceptable."""
    if not isinstance(payload, dict):
        return "request body must be a JSON object"
    if not partial:
        missing = REQUIRED_FIELDS - payload.keys()
        if missing:
            return "missing required field(s): " + ", ".join(sorted(missing))
    if "status" in payload and payload["status"] not in VALID_STATUSES:
        return "status must be one of: armed, disarmed"
    if "firmware" in payload and not re.match(r"^\d+\.\d+\.\d+$",
                                              str(payload["firmware"])):
        return "firmware must be in x.y.z format"
    return None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    # -- helpers ---------------------------------------------------------
    def _send(self, code, obj=None):
        body = b"" if obj is None else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        try:
            return json.loads(raw.decode() or "null")
        except (ValueError, UnicodeDecodeError):
            return "__INVALID__"

    def log_message(self, *args):  # keep test output clean
        pass

    # -- routing ---------------------------------------------------------
    def _route(self, method):
        path = self.path.split("?")[0].rstrip("/") or "/"
        m = re.match(r"^/devices/(\d+)(/readings|/arm|/disarm)?$", path)

        if method == "GET" and path == "/health":
            return self._send(200, {"status": "ok", "service": "device-api-stub"})

        if path == "/devices":
            if method == "GET":
                return self._send(200, {"devices": STORE.list()})
            if method == "POST":
                payload = self._read_json()
                if payload == "__INVALID__":
                    return self._send(400, {"error": "invalid JSON body"})
                err = validate_payload(payload)
                if err:
                    return self._send(400, {"error": err})
                return self._send(201, STORE.create(payload))

        if m:
            device_id = int(m.group(1))
            suffix = m.group(2)
            device = STORE.get(device_id)
            if method == "GET" and suffix == "/readings":
                readings = STORE.readings(device_id)
                if readings is None:
                    return self._send(404, {"error": "device not found"})
                return self._send(200, readings)
            if device is None:
                return self._send(404, {"error": "device not found"})
            if method == "GET" and suffix is None:
                return self._send(200, device)
            if method == "PUT" and suffix is None:
                payload = self._read_json()
                if payload == "__INVALID__":
                    return self._send(400, {"error": "invalid JSON body"})
                err = validate_payload(payload, partial=True)
                if err:
                    return self._send(400, {"error": err})
                payload.pop("id", None)
                return self._send(200, STORE.update(device_id, payload))
            if method == "DELETE" and suffix is None:
                STORE.delete(device_id)
                return self._send(204)
            if method == "POST" and suffix in ("/arm", "/disarm"):
                new_status = "armed" if suffix == "/arm" else "disarmed"
                return self._send(200, STORE.update(device_id,
                                                    {"status": new_status}))
        return self._send(404, {"error": "route not found"})

    def do_GET(self):
        self._route("GET")

    def do_POST(self):
        self._route("POST")

    def do_PUT(self):
        self._route("PUT")

    def do_DELETE(self):
        self._route("DELETE")


def make_server(host="127.0.0.1", port=0):
    """Create (but do not start) the stub server. Port 0 = ephemeral."""
    STORE.reset()
    return ThreadingHTTPServer((host, port), Handler)


def main():
    server = make_server(port=8765)
    print("Stub device API listening on http://127.0.0.1:8765")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
