import json
import urllib.parse
import urllib.request

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/api/locations", tags=["locations"])

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "Deligan/1.0 (location autocomplete; contact@deligan.app)"


def _format_place(item: dict) -> str | None:
    addr = item.get("address") or {}
    name = (
        addr.get("city")
        or addr.get("town")
        or addr.get("village")
        or addr.get("municipality")
        or addr.get("hamlet")
        or addr.get("suburb")
        or addr.get("county")
        or item.get("name")
    )
    if not name:
        return None

    state = addr.get("state") or addr.get("region") or addr.get("state_district")
    country = addr.get("country")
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
            "format": "json",
            "addressdetails": 1,
            "limit": 12,
            "accept-language": "en",
        }
    )
    req = urllib.request.Request(
        f"{NOMINATIM_URL}?{params}",
        headers={"User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            raw = json.loads(resp.read())
    except Exception as exc:
        raise HTTPException(502, "Location search unavailable") from exc

    seen: set[str] = set()
    results: list[str] = []
    for item in raw:
        label = _format_place(item)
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
