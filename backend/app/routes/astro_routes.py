"""Panchang, Muhurat, Horoscope, Kundli Matching, Numerology, Palmistry, Learning, Calendar, Reports & Announcements endpoints."""
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, Response, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.astrology.calendar_service import generate_personal_calendar
from app.astrology.horoscope import calculate_horoscope
from app.astrology.kundli import get_nakshatra_info
from app.astrology.learning_centre import get_learning_modules
from app.astrology.matching import match_kundlis
from app.astrology.muhurat import calculate_shubh_muhurat
from app.astrology.numerology import calculate_numerology
from app.astrology.palmistry import analyze_palm_image_bytes, interpret_palmistry
from app.astrology.panchang import calculate_panchang
from app.astrology.pdf_export import generate_calendar_pdf, generate_matching_pdf, generate_numerology_pdf
from app.astrology.remedies import get_remedies_guidance
from app.auth.dependencies import get_current_user, get_optional_user
from app.database import get_db
from app.models.admin import Announcement
from app.models.astrology import KundliMatching, KundliReport, PlanetaryPosition
from app.models.astrotalk import NumerologyReport, PalmistryReading, PersonalCalendarNote
from app.models.user import User
from app.schemas.astrology import MatchingRequest
from app.services.logging_service import record_activity

router = APIRouter(prefix="/api", tags=["Vedic Astrology Modules"])


class NumerologyRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=150)
    date_of_birth: date
    target_year: Optional[int] = Field(default=None, ge=1900, le=2100)


class CalendarNoteRequest(BaseModel):
    event_date: date
    title: str = Field(min_length=1, max_length=200)
    category: str = Field(default="personal", pattern="^(muhurat|fasting|remedy|personal)$")
    notes: Optional[str] = Field(default="", max_length=1000)


@router.get("/panchang")
def get_panchang(
    target_date: Optional[date] = Query(default=None, alias="date"),
    lat: float = Query(default=22.5726, ge=-90.0, le=90.0),
    lon: float = Query(default=88.3639, ge=-180.0, le=180.0),
    tz: str = Query(default="Asia/Kolkata", max_length=64),
    city: str = Query(default="Kolkata, India", max_length=150),
):
    return calculate_panchang(
        target_date=target_date or date.today(),
        latitude=lat,
        longitude=lon,
        timezone_name=tz,
        city_label=city,
    )


@router.get("/muhurat")
def get_shubh_muhurat(
    request: Request,
    target_date: Optional[date] = Query(default=None, alias="date"),
    lat: float = Query(default=22.5726, ge=-90.0, le=90.0),
    lon: float = Query(default=88.3639, ge=-180.0, le=180.0),
    tz: str = Query(default="Asia/Kolkata", max_length=64),
    city: str = Query(default="Kolkata, India", max_length=150),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    d = target_date or date.today()
    res = calculate_shubh_muhurat(d, lat, lon, tz, city)
    if current_user:
        record_activity(
            db,
            event_type="MUHURAT_VIEW",
            description=f"Viewed Shubh Muhurat for {d.isoformat()} ({city})",
            user_id=current_user.id,
            actor_email=current_user.email,
            ip_address=request.client.host if request.client else None,
            commit=True,
        )
    return res


@router.get("/horoscope")
def get_horoscope(
    request: Request,
    rashi: Optional[str] = Query(default=None, max_length=32),
    period: str = Query(default="daily", pattern="^(daily|tomorrow|weekly|monthly|yearly)$"),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    res = calculate_horoscope(rashi_filter=rashi, period=period)
    if current_user:
        record_activity(
            db,
            event_type="HOROSCOPE_VIEW",
            description=f"Viewed {period} horoscope" + (f" ({rashi})" if rashi else ""),
            user_id=current_user.id,
            actor_email=current_user.email,
            ip_address=request.client.host if request.client else None,
            commit=True,
        )
    return res


@router.post("/kundli/matching")
def kundli_matching_endpoint(
    payload: MatchingRequest,
    request: Request,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    p1 = payload.person1.model_dump(mode="json")
    p2 = payload.person2.model_dump(mode="json")
    result = match_kundlis(p1, p2)

    saved_id = None
    if current_user:
        rec = KundliMatching(
            user_id=current_user.id,
            person1_name=p1["full_name"],
            person2_name=p2["full_name"],
            person1_birth_json=p1,
            person2_birth_json=p2,
            total_guna_score=result["total_guna_score"],
            max_guna_score=result["max_guna_score"],
            ashtakoota_json=result["ashtakoota"],
            mangal_dosha_json=result["mangal_dosha"],
            charts_json=result["charts"],
            interpretation=result["interpretation"],
        )
        db.add(rec)
        db.flush()
        saved_id = rec.id
        record_activity(
            db,
            event_type="KUNDLI_MATCHING",
            description=f"Ashtakoota matching ({result['total_guna_score']}/36)",
            user_id=current_user.id,
            actor_email=current_user.email,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        db.commit()

    return {"id": saved_id, **result}


@router.get("/kundli/matching/history")
def matching_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(KundliMatching)
        .filter(KundliMatching.user_id == current_user.id)
        .order_by(KundliMatching.created_at.desc())
        .limit(20)
        .all()
    )
    return {
        "history": [
            {
                "id": r.id,
                "person1_name": r.person1_name,
                "person2_name": r.person2_name,
                "total_guna_score": r.total_guna_score,
                "max_guna_score": r.max_guna_score,
                "interpretation": r.interpretation,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.get("/kundli/matching/{matching_id}/pdf")
def export_matching_pdf(matching_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(KundliMatching).filter(KundliMatching.id == matching_id, KundliMatching.user_id == current_user.id).first()
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Matching record not found.")
    pdf_bytes = generate_matching_pdf({
        "person1_name": rec.person1_name,
        "person2_name": rec.person2_name,
        "total_guna_score": rec.total_guna_score,
        "max_guna_score": rec.max_guna_score,
        "ashtakoota": rec.ashtakoota_json,
        "interpretation": rec.interpretation,
    })
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="Kundli_Matching_{rec.id[:8]}.pdf"'},
    )


@router.post("/numerology/calculate")
def numerology_calculate(
    payload: NumerologyRequest,
    request: Request,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    result = calculate_numerology(payload.full_name, payload.date_of_birth, target_year=payload.target_year)
    saved_id = None
    if current_user:
        rec = NumerologyReport(
            user_id=current_user.id,
            full_name=payload.full_name.strip(),
            date_of_birth=payload.date_of_birth,
            mulank=result["mulank"],
            bhagyank=result["bhagyank"],
            name_number_chaldean=result["name_number_chaldean"],
            name_number_pythagorean=result["name_number_pythagorean"],
            personal_year=result["personal_year"],
            loshu_grid_json=result["loshu_grid"],
            interpretation_json=result["interpretations"],
        )
        db.add(rec)
        db.flush()
        saved_id = rec.id
        record_activity(
            db,
            event_type="NUMEROLOGY_GENERATED",
            description=f"Numerology calculated (Mulank {result['mulank']}, Bhagyank {result['bhagyank']})",
            user_id=current_user.id,
            actor_email=current_user.email,
            ip_address=request.client.host if request.client else None,
        )
        db.commit()
    return {"id": saved_id, **result}


@router.get("/numerology/my")
def numerology_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(NumerologyReport)
        .filter(NumerologyReport.user_id == current_user.id)
        .order_by(NumerologyReport.created_at.desc())
        .limit(20)
        .all()
    )
    return {
        "reports": [
            {
                "id": r.id,
                "full_name": r.full_name,
                "date_of_birth": r.date_of_birth.isoformat(),
                "mulank": r.mulank,
                "bhagyank": r.bhagyank,
                "name_number_chaldean": r.name_number_chaldean,
                "name_number_pythagorean": r.name_number_pythagorean,
                "personal_year": r.personal_year,
                "loshu_grid": r.loshu_grid_json,
                "interpretations": r.interpretation_json,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.get("/numerology/{report_id}/pdf")
def export_numerology_pdf(report_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.query(NumerologyReport).filter(NumerologyReport.id == report_id, NumerologyReport.user_id == current_user.id).first()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Numerology report not found.")
    pdf_bytes = generate_numerology_pdf({
        "full_name": r.full_name,
        "date_of_birth": r.date_of_birth.isoformat(),
        "mulank": r.mulank,
        "bhagyank": r.bhagyank,
        "name_number_chaldean": r.name_number_chaldean,
        "name_number_pythagorean": r.name_number_pythagorean,
        "personal_year": r.personal_year,
        "loshu_grid": r.loshu_grid_json,
        "interpretations": r.interpretation_json,
        "disclaimer": "Numerology is a traditional symbolic system for self-reflection and does not guarantee future events.",
    })
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="Numerology_{r.full_name.replace(" ", "_")}.pdf"'},
    )


@router.post("/palmistry/analyze")
async def palmistry_analyze(
    request: Request,
    hand_side: str = Form(default="right"),
    hand_shape: str = Form(default="Earth"),
    heart_line: str = Form(default="deep_curved"),
    head_line: str = Form(default="long_clear"),
    life_line: str = Form(default="wide_sweeping"),
    fate_line: str = Form(default="strong_vertical"),
    dominant_mount: str = Form(default="Jupiter"),
    palm_image: Optional[UploadFile] = File(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    image_metrics = None
    filename = None
    if palm_image and palm_image.filename:
        raw = await palm_image.read()
        if len(raw) > 8 * 1024 * 1024:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Image size must be under 8 MB.")
        try:
            image_metrics = analyze_palm_image_bytes(raw)
            filename = palm_image.filename[:200]
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file must be a valid image (PNG/JPG/WEBP).")

    result = interpret_palmistry(
        hand_side=hand_side,
        hand_shape=hand_shape,
        heart_line=heart_line,
        head_line=head_line,
        life_line=life_line,
        fate_line=fate_line,
        dominant_mount=dominant_mount,
        image_metrics=image_metrics,
    )

    saved_id = None
    if current_user:
        rec = PalmistryReading(
            user_id=current_user.id,
            hand_side=hand_side,
            hand_shape=hand_shape,
            image_filename=filename,
            image_metrics_json=image_metrics,
            line_observations_json=result["line_observations"],
            interpretation=result["interpretation"],
        )
        db.add(rec)
        db.flush()
        saved_id = rec.id
        record_activity(
            db,
            event_type="PALMISTRY_READING",
            description=f"Palmistry reading ({hand_side} hand, {hand_shape})",
            user_id=current_user.id,
            actor_email=current_user.email,
            ip_address=request.client.host if request.client else None,
        )
        db.commit()

    return {"id": saved_id, **result}


@router.get("/palmistry/my")
def palmistry_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(PalmistryReading)
        .filter(PalmistryReading.user_id == current_user.id)
        .order_by(PalmistryReading.created_at.desc())
        .limit(15)
        .all()
    )
    return {
        "readings": [
            {
                "id": r.id,
                "hand_side": r.hand_side,
                "hand_shape": r.hand_shape,
                "image_filename": r.image_filename,
                "image_metrics": r.image_metrics_json,
                "line_observations": r.line_observations_json,
                "interpretation": r.interpretation,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.get("/learning-centre")
def learning_centre(category: Optional[str] = Query(default=None, max_length=64)):
    return get_learning_modules(category=category)


def _get_user_lunar_anchor(db: Session, user: Optional[User]) -> tuple[Optional[int], Optional[int], float, float, str]:
    lat, lon, tz_name = 22.5726, 88.3639, "Asia/Kolkata"
    moon_sign_idx = None
    moon_nak_idx = None
    if user:
        latest = (
            db.query(KundliReport)
            .filter(KundliReport.user_id == user.id)
            .order_by(KundliReport.created_at.desc())
            .first()
        )
        if latest:
            if latest.birth_detail:
                lat = latest.birth_detail.latitude
                lon = latest.birth_detail.longitude
                tz_name = latest.birth_detail.timezone
            moon_row = (
                db.query(PlanetaryPosition)
                .filter(PlanetaryPosition.kundli_report_id == latest.id, PlanetaryPosition.planet_name == "Moon")
                .first()
            )
            if moon_row:
                moon_sign_idx = moon_row.sign_index
                moon_nak_idx = get_nakshatra_info(moon_row.longitude)["index"]
    return moon_sign_idx, moon_nak_idx, lat, lon, tz_name


@router.get("/calendar")
def get_personal_calendar(
    year: Optional[int] = Query(default=None, ge=1950, le=2100),
    month: Optional[int] = Query(default=None, ge=1, le=12),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    today = date.today()
    yr = year or today.year
    mo = month or today.month
    moon_s, moon_n, lat, lon, tz_name = _get_user_lunar_anchor(db, current_user)
    cal = generate_personal_calendar(yr, mo, lat, lon, tz_name, moon_s, moon_n)

    notes = []
    if current_user:
        rows = (
            db.query(PersonalCalendarNote)
            .filter(PersonalCalendarNote.user_id == current_user.id)
            .order_by(PersonalCalendarNote.event_date.asc())
            .all()
        )
        notes = [
            {
                "id": n.id,
                "event_date": n.event_date.isoformat(),
                "title": n.title,
                "category": n.category,
                "notes": n.notes,
            }
            for n in rows
            if n.event_date.year == yr and n.event_date.month == mo
        ]

    return {**cal, "notes": notes}


@router.post("/calendar/notes", status_code=status.HTTP_201_CREATED)
def add_calendar_note(
    payload: CalendarNoteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    note = PersonalCalendarNote(
        user_id=current_user.id,
        event_date=payload.event_date,
        title=payload.title.strip(),
        category=payload.category,
        notes=(payload.notes or "").strip(),
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return {
        "id": note.id,
        "event_date": note.event_date.isoformat(),
        "title": note.title,
        "category": note.category,
        "notes": note.notes,
    }


@router.delete("/calendar/notes/{note_id}")
def delete_calendar_note(note_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    note = db.query(PersonalCalendarNote).filter(PersonalCalendarNote.id == note_id, PersonalCalendarNote.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calendar note not found.")
    db.delete(note)
    db.commit()
    return {"message": "Calendar note deleted."}


@router.get("/calendar/pdf")
def export_calendar_pdf(
    year: Optional[int] = Query(default=None, ge=1950, le=2100),
    month: Optional[int] = Query(default=None, ge=1, le=12),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    today = date.today()
    yr = year or today.year
    mo = month or today.month
    moon_s, moon_n, lat, lon, tz_name = _get_user_lunar_anchor(db, current_user)
    cal = generate_personal_calendar(yr, mo, lat, lon, tz_name, moon_s, moon_n)
    pdf_bytes = generate_calendar_pdf(cal)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="Vedic_Calendar_{yr}_{mo:02d}.pdf"'},
    )


@router.get("/reports/summary")
def downloadable_reports_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    kundlis = db.query(KundliReport).filter(KundliReport.user_id == current_user.id).order_by(KundliReport.created_at.desc()).limit(20).all()
    matchings = db.query(KundliMatching).filter(KundliMatching.user_id == current_user.id).order_by(KundliMatching.created_at.desc()).limit(20).all()
    nums = db.query(NumerologyReport).filter(NumerologyReport.user_id == current_user.id).order_by(NumerologyReport.created_at.desc()).limit(20).all()
    return {
        "kundlis": [
            {"id": k.id, "title": k.title, "ascendant": k.ascendant_sign, "moon_sign": k.moon_sign, "pdf_url": f"/api/kundli/{k.id}/pdf", "created_at": k.created_at.isoformat()}
            for k in kundlis
        ],
        "matchings": [
            {"id": m.id, "title": f"{m.person1_name} & {m.person2_name}", "score": m.total_guna_score, "pdf_url": f"/api/kundli/matching/{m.id}/pdf", "created_at": m.created_at.isoformat()}
            for m in matchings
        ],
        "numerology": [
            {"id": n.id, "title": f"{n.full_name} (Mulank {n.mulank} / Bhagyank {n.bhagyank})", "pdf_url": f"/api/numerology/{n.id}/pdf", "created_at": n.created_at.isoformat()}
            for n in nums
        ],
    }


@router.get("/remedies")
def get_remedies(current_user: Optional[User] = Depends(get_optional_user), db: Session = Depends(get_db)):
    current_maha = None
    doshas = None
    if current_user:
        latest = (
            db.query(KundliReport)
            .filter(KundliReport.user_id == current_user.id)
            .order_by(KundliReport.created_at.desc())
            .first()
        )
        if latest:
            current_maha = (latest.dasha_json or {}).get("current_mahadasha", {}).get("planet")
            doshas = (latest.yogas_doshas_json or {}).get("doshas")
    return get_remedies_guidance(current_mahadasha=current_maha, doshas=doshas)


@router.get("/announcements")
def public_announcements(db: Session = Depends(get_db)):
    items = (
        db.query(Announcement)
        .filter(Announcement.is_active == True)
        .order_by(Announcement.created_at.desc())
        .limit(5)
        .all()
    )
    return {
        "announcements": [
            {"id": a.id, "title": a.title, "message": a.message, "level": a.level, "created_at": a.created_at.isoformat()}
            for a in items
        ]
    }
