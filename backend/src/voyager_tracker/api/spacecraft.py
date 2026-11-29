from typing import Annotated, Literal

import httpx2
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from voyager_tracker.schemas.spacecraft import (
    SpacecraftResponse,
    SpacecraftSummary,
    UnavailableSpacecraft,
)
from voyager_tracker.services import horizons

router = APIRouter(prefix="/api", tags=["spacecraft"])


class ErrorResponse(BaseModel):
    detail: str


def get_voyager_1_state() -> SpacecraftResponse:
    try:
        return horizons.get_current_voyager_1_state()
    except httpx2.TimeoutException as exc:
        raise HTTPException(
            status_code=504, detail="Horizons request timed out."
        ) from exc
    except httpx2.ConnectError as exc:
        raise HTTPException(status_code=503, detail="Horizons is unavailable.") from exc
    except httpx2.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502, detail="Horizons returned an HTTP error."
        ) from exc
    except httpx2.RequestError as exc:
        raise HTTPException(status_code=503, detail="Horizons is unavailable.") from exc
    except (horizons.HorizonsResponseError, ValueError) as exc:
        raise HTTPException(
            status_code=502, detail="Horizons returned invalid data."
        ) from exc


def get_voyager_2_state() -> SpacecraftResponse:
    try:
        return horizons.get_current_voyager_2_state()
    except httpx2.TimeoutException as exc:
        raise HTTPException(
            status_code=504, detail="Horizons request timed out."
        ) from exc
    except httpx2.ConnectError as exc:
        raise HTTPException(status_code=503, detail="Horizons is unavailable.") from exc
    except httpx2.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502, detail="Horizons returned an HTTP error."
        ) from exc
    except httpx2.RequestError as exc:
        raise HTTPException(status_code=503, detail="Horizons is unavailable.") from exc
    except (horizons.HorizonsResponseError, ValueError) as exc:
        raise HTTPException(
            status_code=502, detail="Horizons returned invalid data."
        ) from exc


def get_spacecraft_state(
    spacecraft_id: Literal["voyager-1", "voyager-2"],
) -> SpacecraftResponse:
    if spacecraft_id == "voyager-1":
        return get_voyager_1_state()
    return get_voyager_2_state()


@router.get("/spacecraft")
def get_spacecraft_summary() -> SpacecraftSummary:
    """Return both spacecraft, preserving successful entries on partial failure."""
    spacecraft: list[SpacecraftResponse] = []
    unavailable: list[UnavailableSpacecraft] = []
    spacecrafts: list[
        tuple[Literal["voyager-1", "voyager-2"], Literal["Voyager 1", "Voyager 2"]]
    ] = [
        ("voyager-1", "Voyager 1"),
        ("voyager-2", "Voyager 2"),
    ]
    for spacecraft_id, name in spacecrafts:
        try:
            spacecraft.append(horizons.get_current_spacecraft_state(spacecraft_id))
        except httpx2.TimeoutException:
            unavailable.append(
                UnavailableSpacecraft(spacecraft=name, detail="request timed out")
            )
        except httpx2.ConnectError:
            unavailable.append(
                UnavailableSpacecraft(spacecraft=name, detail="Horizons unavailable")
            )
        except httpx2.HTTPStatusError:
            unavailable.append(
                UnavailableSpacecraft(spacecraft=name, detail="upstream HTTP error")
            )
        except httpx2.RequestError:
            unavailable.append(
                UnavailableSpacecraft(spacecraft=name, detail="Horizons unavailable")
            )
        except (horizons.HorizonsResponseError, ValueError):
            unavailable.append(
                UnavailableSpacecraft(spacecraft=name, detail="invalid upstream data")
            )
    return SpacecraftSummary(spacecraft=spacecraft, unavailable=unavailable)


@router.get(
    "/spacecraft/{spacecraft_id}",
    responses={
        502: {"model": ErrorResponse, "description": "Invalid or upstream HTTP error"},
        503: {"model": ErrorResponse, "description": "Horizons unavailable"},
        504: {"model": ErrorResponse, "description": "Horizons timed out"},
    },
)
def get_spacecraft(
    spacecraft_id: Literal["voyager-1", "voyager-2"],
    state: Annotated[SpacecraftResponse, Depends(get_spacecraft_state)],
) -> SpacecraftResponse:
    """Return the most recent validated whole-hour Voyager state from Horizons."""
    return state
