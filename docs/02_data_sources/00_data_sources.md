# Voyager Tracker — Data Sources

This document records where application data comes from, how it is interpreted, and what has been verified. Update it when integrations or query conventions change. Use the development diary for chronological implementation history.

Last documented: November 29, 2026.

## Integration Status

| Source | Intended use | Status |
| --- | --- | --- |
| JPL Horizons | Calculated spacecraft positions and velocities | Both targets implemented; Voyager 1 sample compared with official output; independent Voyager 2 numeric verification remains open |
| NASA Image and Video Library | Historic mission images and metadata | Search integration implemented; asset-specific usage terms still require review |
| NASA/JPL mission publications | Curated milestones and mission updates | Local timeline implemented; no automated feed |
| Planetary Data System (PDS) | Optional archival science data and images | Future exploration; no specific dataset selected |

## 1. JPL Horizons

### Purpose and Official References

Horizons supplies the calculated position and velocity data used by the initial backend workflow.

- [API documentation](https://ssd-api.jpl.nasa.gov/doc/horizons.html)
- [System manual](https://ssd.jpl.nasa.gov/horizons/manual.html)
- [Interactive interface](https://ssd.jpl.nasa.gov/horizons/app.html)
- Request endpoint: `https://ssd.jpl.nasa.gov/api/horizons.api`
- Request method used: `GET`

### Current Implementation

| Component | Location or function |
| --- | --- |
| Request and parsing service | `backend/src/voyager_tracker/services/horizons.py` |
| Parsed state model | `backend/src/voyager_tracker/schemas/spacecraft.py` |
| Public response contract | `SpacecraftResponse` in `backend/src/voyager_tracker/schemas/spacecraft.py` |
| Fetch report and retrieval time | `fetch_voyager_1()` (shared for both targets) |
| Extract table | `extract_ephemeris_rows()` |
| Parse row | `parse_ephemeris_row()` |
| Combined workflow | `get_voyager_1_states()` |
| Latest whole-hour response and cache | `get_current_spacecraft_state()` |

The fixed samples remain the defaults for `get_voyager_1_states()` and
`get_voyager_2_states()`. For a recent position, the current-state service
rounds UTC down to the hour, requests that epoch and the preceding hour for
both Sun and Earth centers, and returns the latest matching state without
interpolation. The state can be more than an hour old if the upstream request
is slow or a stale response is returned. The current-time
query is restricted to the conservative 1981-01-01 through 2100-01-01
trajectory interval, with the upper bound exclusive; requests outside that
interval fail explicitly. The individual and combined spacecraft routes expose
these responses.

The recorded response and its request metadata are in
`backend/tests/fixtures/horizons/voyager_1_sun_vectors_2026-10-19.json`.
Horizons requires no credentials for this request. To refresh the fixture after
the sample query changes, run `uv run python scripts/capture_horizons_fixture.py`
from `backend/` and review the resulting diff.

### Target Identifiers

| Spacecraft | Horizons identifier | Project verification |
| --- | --- | --- |
| Voyager 1 | `-31` | Confirmed by the returned report |
| Voyager 2 | `-32` | Implemented; fixture values still need an independently recorded comparison with official output |

### Verified Sample Query

The following values match the successful Voyager 1 request. Quotes shown inside strings are part of the parameter values passed to Horizons; `httpx2` handles URL encoding.

```python
params = {
    "format": "json",
    "COMMAND": "'-31'",
    "OBJ_DATA": "'YES'",
    "MAKE_EPHEM": "'YES'",
    "EPHEM_TYPE": "'VECTORS'",
    "CENTER": "'500@10'",
    "START_TIME": "'2026-10-19 00:00'",
    "STOP_TIME": "'2026-10-19 01:00'",
    "STEP_SIZE": "'1 h'",
    "TIME_TYPE": "'UT'",
    "REF_SYSTEM": "'ICRF'",
    "REF_PLANE": "'FRAME'",
    "OUT_UNITS": "'KM-S'",
    "VEC_CORR": "'NONE'",
    "VEC_TABLE": "'2'",
    "CSV_FORMAT": "'YES'",
}
```

| Setting | Interpretation |
| --- | --- |
| `CENTER='500@10'` | Origin at the center of the Sun |
| `EPHEM_TYPE='VECTORS'` | Cartesian state vectors |
| `REF_SYSTEM='ICRF'`, `REF_PLANE='FRAME'` | Components expressed along the ICRF frame axes |
| `OUT_UNITS='KM-S'` | Positions in km and velocity components in km/s |
| `VEC_CORR='NONE'` | Geometric states with no light-time or aberration correction applied |
| `VEC_TABLE='2'` | Position and velocity components |
| `TIME_TYPE='UT'` | Reported UT times; the returned report identifies dates after 1962 as UTC |
| Sample interval | Two output epochs, one hour apart |

Changing these settings changes the meaning of the values. Preserve the query configuration alongside any stored response fixtures.

### Response Structure

The HTTP response is a JSON envelope. Its `result` value contains a text report, including metadata, a CSV-style table, and explanatory notes. JSON output does not mean the vector rows are separate JSON objects.

The data table is bounded by:

```text
$$SOE
...data rows...
$$EOE
```

Each row in the current format contains:

| Index | Source column | Application field | Meaning / units |
| --- | --- | --- | --- |
| 0 | `JDUT` | `julian_date` | Julian day value on the requested UT time scale |
| 1 | Calendar Date (UT) | `epoch_utc` | Sample calendar epoch as a timezone-aware UTC datetime |
| 2 | `X` | `x_km` | X position component, km |
| 3 | `Y` | `y_km` | Y position component, km |
| 4 | `Z` | `z_km` | Z position component, km |
| 5 | `VX` | `vx_km_s` | X velocity component, km/s |
| 6 | `VY` | `vy_km_s` | Y velocity component, km/s |
| 7 | `VZ` | `vz_km_s` | Z velocity component, km/s |

Rows end with a trailing comma. The parser removes the resulting final empty field before checking for eight fields. Numerical strings, including scientific notation, are converted to finite floats. The parser converts the calendar epoch, such as `A.D. 2026-Oct-19 00:00:00.0000`, to a UTC-aware datetime. The service rejects future epochs rather than treating predicted UT as definitive UTC; the current query uses only elapsed hours. Horizons may use the last known leap second for future UT even if the table itself does not show `UT~`. Before accepting future epochs, explicitly preserve that uncertainty and the source time scale.

### Derived Quantities

Distance from the selected origin:

```python
distance_from_sun_km = hypot(x_km, y_km, z_km)
```

Speed relative to the selected origin:

```python
speed_relative_to_sun_km_s = hypot(vx_km_s, vy_km_s, vz_km_s)
```

These names are valid because the current query is Sun-centered. They must not be reused unchanged for a query with another origin.

Negative components indicate direction along an axis. Vector magnitudes are nonnegative. Total speed is different from radial recession speed, which measures only the velocity component along the position vector.

The model exposes these magnitudes as Pydantic computed fields, including in serialized output. A public response schema must expose the intended calculated values.

### Observed Sample Results

| Epoch (UTC) | Sun-relative distance (km, rounded) | Sun-relative speed (km/s, rounded) |
| --- | --- | --- |
| 2026-10-19 00:00 | 25,744,686,544 | 16.918 |
| 2026-10-19 01:00 | 25,744,747,318 | 16.918 |

These are recorded development outputs, not current-position values or an independent validation dataset. Keep full numerical precision internally and round only for display.

On 2026-11-26 UTC, the two parsed fixture rows were compared with a fresh
Horizons API text response using the same sample query, changing only `format`
from `json` to `text`. Both epochs, Julian dates, and all six vector components
matched the printed output; the report also confirmed Voyager 1, Sun center,
ICRF, geometric states, km and km/s, and UT. This checks parsing against
official output, not the physical accuracy of the trajectory.

### Time and Provenance

Keep the following distinct:

- **Position epoch:** The instant represented by a state vector.
- **Retrieval time:** When the application obtained the report.
- **Trajectory revision:** The source model/version described in the report.
- **Cache age:** Time elapsed since the successful retrieval.

The report's `Revised: Aug 19, 2022` heading is not the position epoch. The verified report identifies the trajectory source as `Voyager_1_ST+refit2022_m` and describes a 2022 refit of historical tracking data followed by extrapolation. It explicitly distinguishes that tracking history from onboard telemetry.

The `SpacecraftResponse` contract contains the state, spacecraft identity, source,
Sun origin, ICRF frame, UTC time scale, units, geometric correction, and retrieval
time, along with Earth distance, signal-delay approximations and cache metadata.
Retrieval time is the later of the two upstream response times, not the position
epoch, and is preserved on cache hits. Trajectory revision is not included in
the response.

### Limitations

- Positions are calculated ephemerides, not direct live telemetry measurements.
- The sample query remains fixed even when the program is run later; the separate current query returns the latest whole-hour state.
- Sun-relative distance is not distance from Earth.
- Geometric states do not include signal propagation corrections.
- Query success does not establish the accuracy of the underlying trajectory prediction.
- Future time conversions can be affected by unknown leap seconds; consult the report's time notes when selecting a long-range strategy.
- The report contains background mission notes; do not treat every historical statement there as a separately verified timeline entry.

### Error Handling and Verification

Currently implemented checks include an HTTP timeout, HTTP status checking, an API-level `error` check, table-marker checks, expected field count, and numerical/model conversion.

HTTP status, connection, and timeout errors retain their `httpx2` types in the
service. Invalid JSON, API errors, malformed reports, uncertain epochs, and
unexpected current-time epochs raise `HorizonsResponseError`. Individual routes
map recognized failures to 502, 503, or 504; the combined route reports
recognized failures in `unavailable` while retaining successes. Routine tests
use fixtures and mocked requests. The Voyager 2 fixture contains table rows but
its retrieval timestamp and independent verification claim have not been
substantiated; its numeric test compares parsed values with constants, not a
fresh official response.

## 2. Earth-Relative Distance and Signal Delay

Earth-relative values use a separate Horizons vector request centered on `500@399` (Earth center), with the same UT epoch, ICRF frame, KM-S units, and geometric correction as the Sun-relative request.

For the educational geometric approximation:

```python
one_way_seconds = earth_distance_km / 299_792.458
round_trip_seconds = 2 * one_way_seconds
```

Use Earth-relative distance, not the existing Sun-relative distance. Label the approximation: it ignores motion during signal travel and spacecraft/ground processing or scheduling delays. If Horizons-provided light time is used instead, document its convention and avoid applying corrections twice.

## 3. NASA Image and Video Library

- [Official library](https://images.nasa.gov/)
- Search endpoint: `https://images-api.nasa.gov/search`
- Implemented query shape: `q=Voyager 1|Voyager 2`, `media_type=image`, bounded `page` and `page_size`.
- Purpose: Historic mission images with descriptive metadata and source attribution.

The verified response envelope contains `collection.metadata.total_hits`, `collection.items`, item `data` metadata, item `href`, and item `links`. Asset links provide alternate, canonical and preview image URLs.

The backend normalizes `nasa_id`, title, description, date, center, secondary creator, collection URL, image URL and thumbnail URL. Missing optional metadata is omitted or represented as `null`; items without a usable identifier, title, collection URL or image URL are skipped.

The search query is selected for one Voyager spacecraft, but relevance of each
upstream result is not independently verified. Pagination is bounded to pages
1–100 and page sizes 1–20. Results are cached separately from positions. The
backend maps `secondary_creator` to an optional credit; it does not retrieve or
verify asset-specific usage terms. Review each asset's credits and terms rather
than assuming a blanket public-domain status.

The upstream descriptions and titles are treated as untrusted text. The frontend should not render them as HTML.

## 4. NASA/JPL Mission Publications

- [NASA Voyager mission page](https://science.nasa.gov/mission/voyager/)
- Purpose: Manually curated milestones, mission context, and dated status updates.

The project stores a small curated timeline in
`backend/src/voyager_tracker/data/timeline.json` rather than scraping mission
webpages. The loader validates entries and chronological order; the API supports
an optional spacecraft filter. No automated status API has been verified.
Current entries contain spacecraft, event date, title, description, and source
URL. They do not contain publication or last-reviewed dates. If status updates
are added, preserve:

| Field | Purpose |
| --- | --- |
| Spacecraft | Identify Voyager 1, Voyager 2, or both |
| Event date | When the milestone occurred |
| Publication date, when relevant | When a status statement was published |
| Title and summary | Explain the event in original wording |
| Source URL | Let readers verify the statement |
| Last reviewed date | Record the project's verification date |

Historical and current health statements must be dated. Do not imply that a curated update represents continuous monitoring. Power, signal strength, and subsystem telemetry remain outside the MVP without a verified appropriate source.

## 5. Planetary Data System — Future Exploration

- [Official PDS portal](https://pds.nasa.gov/)
- Intended use: Optional links to archival Voyager science and image products.

No dataset, collection, product format, or access endpoint has been selected. PDS is an archive ecosystem, not an assumed single application-ready Voyager API. Record the exact collection, identifiers, documentation, calibration level, units, and access method before integrating a product.

## 6. Shared Data-Handling Policy

### Caching

Position cache keys contain spacecraft and requested start/stop epochs; origin,
frame, units, and correction are fixed by the service. The default TTL is 300
seconds. On refresh failure, an entry for the same key may be returned as stale
if its retrieval age is at most 3600 seconds. A new hour uses a different key,
so a previous hour's entry is not a fallback. The current fallback catches
unexpected exceptions as well as upstream failures; narrowing it remains open
as BE-AUD-009.

Image searches have a separate cache keyed by spacecraft, page, and page size,
with a default TTL of 900 seconds and no stale fallback. The timeline is loaded
locally on request. Caches are process-local, reset on restart, and are not
shared between workers. Position hits preserve the original retrieval time.
Verify current service usage guidance before choosing request frequency; no
specific rate limit is assumed here.

### Attribution and Rights

Identify NASA/JPL and the applicable data source without suggesting endorsement. Preserve asset-specific credits and verify usage conditions rather than applying a blanket public-domain label to every image or archive product.

### Public Response Metadata

The spacecraft response exposes these conventions:

- Spacecraft identity and source.
- Position epoch with time scale.
- Retrieval timestamp.
- Reference origin and frame.
- Position and velocity units.
- Geometric versus corrected state convention.
- Cache status; states are not interpolated.

Trajectory revision is not exposed and remains a potential future addition.

### Documentation Maintenance

Update this file when a source is verified, query conventions change, metadata is added, or an integration is implemented. Record the reason and implementation details in the corresponding dated development diary entry. Source availability and API behavior should be checked against current official documentation during implementation.
