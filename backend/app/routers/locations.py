import json
import urllib.parse
import urllib.request

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/api/locations", tags=["locations"])

PHOTON_URL = "https://photon.komoot.io/api/"
USER_AGENT = "Deligan/1.0 (location autocomplete)"

PLACE_TYPES = {
    "city",
    "town",
    "village",
    "locality",
    "district",
    "municipality",
    "hamlet",
    "suburb",
}


def _format_place(props: dict) -> str | None:
    name = props.get("name") or props.get("city") or props.get("town")
    if not name:
        return None

    state = props.get("state") or props.get("county")
    country = props.get("country")
    parts: list[str] = []
    for part in (name, state, country):
        if part and part not in parts:
            parts.append(part)
    return ", ".join(parts)


@router.get("/search")
def search_locations(q: str = Query(..., min_length=2, max_length=120)):
    params = urllib.parse.urlencode(
        {
            "q": q.strip(),
            "limit": 12,
            "lang": "en",
            "layer": "city",
        }
    )
    req = urllib.request.Request(
        f"{PHOTON_URL}?{params}",
        headers={"User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            payload = json.loads(resp.read())
    except Exception as exc:
        raise HTTPException(502, "Location search unavailable") from exc

    seen: set[str] = set()
    results: list[str] = []
    for feature in payload.get("features", []):
        props = feature.get("properties") or {}
        place_type = (props.get("type") or props.get("osm_value") or "").lower()
        if place_type and place_type not in PLACE_TYPES:
            continue

        label = _format_place(props)
        if not label:
            continue

        key = label.casefold()
        if key in seen:
            continue
        seen.add(key)
        results.append(label)
        if len(results) >= 8:
            break

    return results
