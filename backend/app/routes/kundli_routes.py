"""Kundli generation, retrieval, PDF export, and city geocoding routes."""
from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.astrology.dasha import calculate_vimshottari_dasha
from app.astrology.ephemeris import parse_local_datetime_to_utc
from app.astrology.geocoding import search_locations
from app.astrology.kundli import generate_full_kundli
from app.astrology.pdf_export import generate_kundli_pdf
from app.astrology.yogas_doshas import analyze_yogas_and_doshas
from app.auth.dependencies import get_current_user
from app.database import get_db
from app.models.astrology import BirthDetail, KundliReport, PlanetaryPosition
from app.models.user import User
from app.schemas.astrology import BirthDetailsInput
from app.services.logging_service import record_activity

router = APIRouter(prefix="/api", tags=["Kundli & Locations"])


def _compute_bundle(payload: BirthDetailsInput) -> Dict[str, Any]:
    kundli = generate_full_kundli(
        full_name=payload.full_name,
        dob=payload.date_of_birth,
        time_of_birth=payload.time_of_birth,
        latitude=payload.latitude,
        longitude=payload.longitude,
        timezone_name=payload.timezone,
        ayanamsa=payload.ayanamsa,
    )
    birth_utc = parse_local_datetime_to_utc(payload.date_of_birth, payload.time_of_birth, payload.timezone)
    dasha = calculate_vimshottari_dasha(kundli["moon_longitude"], birth_utc)
    yogas_doshas = analyze_yogas_and_doshas(kundli)
    return {"kundli": kundli, "dasha": dasha, "yogas_doshas": yogas_doshas}


def _serialize_report(report: KundliReport, db: Session) -> Dict[str, Any]:
    planets = (
        db.query(PlanetaryPosition)
        .filter(PlanetaryPosition.kundli_report_id == report.id)
        .all()
    )
    bd = report.birth_detail
    return {
        "id": report.id,
        "title": report.title,
        "ayanamsa": report.ayanamsa,
        "ayanamsa_value": report.ayanamsa_value,
        "julian_day": report.julian_day,
        "ascendant_sign": report.ascendant_sign,
        "ascendant_degree": report.ascendant_degree,
        "ascendant_nakshatra": report.ascendant_nakshatra,
        "ascendant_pada": report.ascendant_pada,
        "moon_sign": report.moon_sign,
        "sun_sign": report.sun_sign,
        "moon_nakshatra": report.moon_nakshatra,
        "moon_pada": report.moon_pada,
        "charts": report.charts_json,
        "yogas_doshas": report.yogas_doshas_json,
        "dasha": report.dasha_json,
        "birth_details": {
            "id": bd.id,
            "full_name": bd.full_name,
            "date_of_birth": bd.date_of_birth.isoformat(),
            "time_of_birth": bd.time_of_birth,
            "birth_city": bd.birth_city,
            "birth_state": bd.birth_state,
            "birth_country": bd.birth_country,
            "latitude": bd.latitude,
            "longitude": bd.longitude,
            "timezone": bd.timezone,
        } if bd else None,
        "planets": [
            {
                "planet_name": p.planet_name,
                "longitude": p.longitude,
                "sign": p.sign,
                "sign_index": p.sign_index,
                "degree_in_sign": p.degree_in_sign,
                "house": p.house,
                "nakshatra": p.nakshatra,
                "nakshatra_pada": p.nakshatra_pada,
                "nakshatra_lord": p.nakshatra_lord,
                "is_retrograde": p.is_retrograde,
                "speed": p.speed,
                "dignity": p.dignity,
                "aspects": p.aspects_json,
            }
            for p in planets
        ],
        "created_at": report.created_at.isoformat(),
    }


@router.get("/locations/search")
def locations_search(q: str = Query(default="", max_length=120), limit: int = Query(default=8, ge=1, le=20)):
    return {"results": search_locations(q, limit=limit)}


@router.post("/kundli/preview")
def preview_kundli(payload: BirthDetailsInput):
    """Public real calculation preview for the Free Kundli section (no database storage)."""
    bundle = _compute_bundle(payload)
    k = bundle["kundli"]
    return {
        "title": f"{payload.full_name} – Vedic Kundli",
        "ayanamsa": k["ayanamsa"],
        "ayanamsa_value": k["ayanamsa_value"],
        "julian_day": k["julian_day"],
        "engine": k["engine"],
        "ascendant_sign": k["ascendant"]["sign"],
        "ascendant_degree": k["ascendant"]["degree"],
        "ascendant_nakshatra": k["ascendant"]["nakshatra"],
        "ascendant_pada": k["ascendant"]["pada"],
        "moon_sign": k["moon_sign"],
        "sun_sign": k["sun_sign"],
        "moon_nakshatra": k["moon_nakshatra"],
        "moon_pada": k["moon_pada"],
        "planets": k["planets"],
        "house_lords": k["house_lords"],
        "charts": k["charts"],
        "yogas_doshas": bundle["yogas_doshas"],
        "dasha": bundle["dasha"],
        "birth_details": payload.model_dump(mode="json"),
    }


@router.post("/kundli/generate", status_code=status.HTTP_201_CREATED)
def generate_and_save_kundli(
    payload: BirthDetailsInput,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bundle = _compute_bundle(payload)
    k = bundle["kundli"]

    if payload.is_primary:
        db.query(BirthDetail).filter(BirthDetail.user_id == current_user.id, BirthDetail.is_primary == True).update(
            {"is_primary": False}
        )

    bd = BirthDetail(
        user_id=current_user.id,
        label=payload.label,
        full_name=payload.full_name.strip(),
        date_of_birth=payload.date_of_birth,
        time_of_birth=payload.time_of_birth,
        birth_city=payload.birth_city.strip(),
        birth_state=(payload.birth_state or "").strip(),
        birth_country=payload.birth_country.strip(),
        latitude=payload.latitude,
        longitude=payload.longitude,
        timezone=payload.timezone,
        ayanamsa=payload.ayanamsa,
        is_primary=payload.is_primary,
    )
    db.add(bd)
    db.flush()

    charts_payload = {**k["charts"], "house_lords": k["house_lords"]}
    report = KundliReport(
        user_id=current_user.id,
        birth_detail_id=bd.id,
        title=f"{payload.full_name.strip()} – {payload.birth_city.strip()}",
        ayanamsa=k["ayanamsa"],
        ayanamsa_value=k["ayanamsa_value"],
        julian_day=k["julian_day"],
        ascendant_sign=k["ascendant"]["sign"],
        ascendant_degree=k["ascendant"]["degree"],
        ascendant_nakshatra=k["ascendant"]["nakshatra"],
        ascendant_pada=k["ascendant"]["pada"],
        moon_sign=k["moon_sign"],
        sun_sign=k["sun_sign"],
        moon_nakshatra=k["moon_nakshatra"],
        moon_pada=k["moon_pada"],
        charts_json=charts_payload,
        yogas_doshas_json=bundle["yogas_doshas"],
        dasha_json=bundle["dasha"],
    )
    db.add(report)
    db.flush()

    for p in k["planets"]:
        db.add(
            PlanetaryPosition(
                kundli_report_id=report.id,
                planet_name=p["planet_name"],
                longitude=p["longitude"],
                sign=p["sign"],
                sign_index=p["sign_index"],
                degree_in_sign=p["degree_in_sign"],
                house=p["house"],
                nakshatra=p["nakshatra"],
                nakshatra_pada=p["nakshatra_pada"],
                nakshatra_lord=p["nakshatra_lord"],
                is_retrograde=p["is_retrograde"],
                speed=p["speed"],
                dignity=p["dignity"],
                aspects_json=p["aspects"],
            )
        )

    record_activity(
        db,
        event_type="KUNDLI_GENERATED",
        description=f"Generated Vedic Kundli ({k['ascendant']['sign']} Lagna, {k['moon_sign']} Moon)",
        user_id=current_user.id,
        actor_email=current_user.email,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    db.commit()
    db.refresh(report)
    return _serialize_report(report, db)


@router.get("/kundli/my")
def list_my_kundlis(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reports = (
        db.query(KundliReport)
        .filter(KundliReport.user_id == current_user.id)
        .order_by(KundliReport.created_at.desc())
        .all()
    )
    return {"kundlis": [_serialize_report(r, db) for r in reports]}


@router.get("/kundli/{kundli_id}")
def get_kundli(kundli_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = (
        db.query(KundliReport)
        .filter(KundliReport.id == kundli_id, KundliReport.user_id == current_user.id)
        .first()
    )
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kundli report not found.")
    return _serialize_report(report, db)


@router.get("/kundli/{kundli_id}/pdf")
def export_kundli_pdf(kundli_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = (
        db.query(KundliReport)
        .filter(KundliReport.id == kundli_id, KundliReport.user_id == current_user.id)
        .first()
    )
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kundli report not found.")
    serialized = _serialize_report(report, db)
    pdf_bytes = generate_kundli_pdf(
        report_data={
            **serialized,
            "yogas_doshas_json": report.yogas_doshas_json,
            "dasha_json": report.dasha_json,
        },
        birth_info=serialized.get("birth_details") or {},
    )
    safe_name = (serialized.get("birth_details", {}).get("full_name") or "kundli").replace(" ", "_")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_Vedic_Kundli.pdf"'},
    )


@router.delete("/kundli/{kundli_id}")
def delete_kundli(kundli_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = (
        db.query(KundliReport)
        .filter(KundliReport.id == kundli_id, KundliReport.user_id == current_user.id)
        .first()
    )
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kundli report not found.")
    db.delete(report)
    db.commit()
    return {"message": "Kundli report deleted."}
