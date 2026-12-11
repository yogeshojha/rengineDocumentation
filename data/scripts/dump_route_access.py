"""Read-only: print the authentication dependency and the feature gates of every API route as JSON.
Imports the app, opens no connection."""
import json
import sys

from app.api.features import FeatureGate
from app.main import app
from shared.definitions.features import SPECS

NAMES = {
    "get_current_superuser": "administrator",
    "get_current_active_user": "user",
    "get_current_user": "user",
    "get_stream_user": "user",
}


def walk(dep, seen, gates):
    for sub in dep.dependencies:
        name = getattr(sub.call, "__name__", str(sub.call))
        seen.append(name)
        if isinstance(sub.call, FeatureGate):
            gates.append(sub.call)
        walk(sub, seen, gates)


def feature_fields(gates):
    """The features every gate needs. LiveLookupGate (viewdns.py) needs its features only for a live lookup."""
    always, live = [], []
    for gate in gates:
        bucket = live if type(gate).__name__ == "LiveLookupGate" else always
        for f in gate.features:
            if f not in bucket:
                bucket.append(f)
    live = [f for f in live if f not in always]
    return {
        "features": [f.value for f in always],
        "feature_labels": [SPECS[f].label for f in always],
        "live_lookup_features": [f.value for f in live],
        "live_lookup_feature_labels": [SPECS[f].label for f in live],
    }


def routes():
    for route in app.routes:
        contexts = getattr(route, "effective_route_contexts", None)
        if contexts is None:
            yield route
        else:
            yield from contexts()


out = []
for route in routes():
    if not hasattr(route, "dependant") or not hasattr(route, "methods"):
        continue
    names, gates = [], []
    walk(route.dependant, names, gates)
    level = "none"
    for n in names:
        if n in NAMES:
            if NAMES[n] == "administrator" or level == "none":
                level = NAMES[n]
    other = sorted({n for n in names if ("token" in n.lower() or "connector" in n.lower() or "mcp" in n.lower()) and n not in NAMES})
    for method in sorted(route.methods):
        out.append({"method": method, "path": route.path, "access": level, "other_auth": other, **feature_fields(gates)})
sys.stdout.write(json.dumps(sorted(out, key=lambda r: (r["path"], r["method"])), indent=1) + "\n")
