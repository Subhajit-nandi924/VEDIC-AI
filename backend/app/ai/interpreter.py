"""
Chart-Grounded Vedic Astrology Interpreter & Multilingual Response Builder.

Grounds every interpretation in actual calculated chart positions, house lords,
Nakshatras, Yogas, Doshas, Vimshottari Dasha, and current planetary transits.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.astrology.ephemeris import calculate_sidereal_positions
from app.astrology.kundli import RASHIS, format_sign

LANGUAGE_LABELS = {
    "banglish": "Banglish (Bengali written naturally in English/Latin letters)",
    "bengali": "Bengali (natural বাংলা script)",
    "hindi": "Hindi (natural देवनागरी script)",
    "hinglish": "Hinglish (Hindi written naturally in English/Latin letters)",
    "mixed_bengali_english": "Mixed Banglish/Bengali and English",
    "mixed_hindi_english": "Mixed Hinglish/Hindi and English",
    "english": "English",
}

DISCLAIMERS = {
    "banglish": "Drishtikon: Vedic jyotish ekti traditional bishwas o byakhya-paddhoti, eti kono guaranteed ba boigganik bhobishyotbani noy.",
    "bengali": "দ্রষ্টব্য: বৈদিক জ্যোতিষ একটি ঐতিহ্যগত বিশ্বাস ও ব্যাখ্যামূলক পদ্ধতি; এটি কোনো নিশ্চিত বা বৈজ্ঞানিক ভবিষ্যদ্বাণী নয়।",
    "hindi": "अस्वीकरण: वैदिक ज्योतिष एक पारंपरिक आस्था और व्याख्या प्रणाली है, यह कोई वैज्ञानिक रूप से सिद्ध या गारंटीकृत भविष्यवाणी नहीं है।",
    "hinglish": "Disclaimer: Vedic astrology ek traditional belief aur interpretation system hai; yeh koi guaranteed ya scientific certainty nahi hai.",
    "mixed_bengali_english": "Note: Vedic astrology ekta traditional belief system — kono event guaranteed noy ba scientific predictive certainty hisebe dhora uchit noy.",
    "mixed_hindi_english": "Note: Vedic astrology ek traditional interpretive system hai; isse guaranteed predictive certainty ke roop mein na lein.",
    "english": "Disclaimer: Vedic astrology is a traditional interpretive and cultural belief system, not scientifically established predictive certainty. Future outcomes are never guaranteed.",
}


def build_chart_context_dict(
    kundli_report: Optional[Any],
    planet_rows: List[Any],
    birth_detail: Optional[Any] = None,
) -> Optional[Dict[str, Any]]:
    if not kundli_report:
        return None

    planets_by_name = {p.planet_name: p for p in planet_rows}
    charts = kundli_report.charts_json or {}
    d1_houses = {h["house"]: h for h in charts.get("D1", {}).get("houses", [])}
    d9_houses = {h["house"]: h for h in charts.get("D9", {}).get("houses", [])}
    d10_houses = {h["house"]: h for h in charts.get("D10", {}).get("houses", [])}

    dasha = kundli_report.dasha_json or {}
    yd = kundli_report.yogas_doshas_json or {}

    # Compute current live sky transits relative to natal Moon
    now_utc = datetime.now(timezone.utc)
    live_eph = calculate_sidereal_positions(now_utc, 28.6139, 77.2090, ayanamsa=kundli_report.ayanamsa)
    moon_sign_idx = planets_by_name["Moon"].sign_index if "Moon" in planets_by_name else 0
    transits = {}
    for pname in ("Jupiter", "Saturn", "Rahu", "Ketu", "Sun", "Venus", "Mars"):
        if pname in live_eph["planets"]:
            lon = float(live_eph["planets"][pname]["longitude"])
            s_idx = int(lon // 30.0) % 12
            transits[pname] = {
                "sign": format_sign(s_idx),
                "house_from_moon": ((s_idx - moon_sign_idx) % 12) + 1,
            }

    planet_summary = {
        p.planet_name: {
            "sign": p.sign,
            "house": p.house,
            "degree": round(p.degree_in_sign, 2),
            "nakshatra": p.nakshatra,
            "pada": p.nakshatra_pada,
            "retrograde": p.is_retrograde,
            "dignity": p.dignity,
            "aspects_houses": (p.aspects_json or {}).get("houses", []),
        }
        for p in planet_rows
    }

    house_lords = {
        h: {
            "sign": d1_houses.get(h, {}).get("sign", ""),
            "lord": d1_houses.get(h, {}).get("lord", ""),
            "occupants": [occ["planet"] for occ in d1_houses.get(h, {}).get("planets", [])],
        }
        for h in range(1, 13)
    }

    return {
        "name": birth_detail.full_name if birth_detail else "User",
        "ayanamsa": kundli_report.ayanamsa,
        "ascendant_sign": kundli_report.ascendant_sign,
        "ascendant_nakshatra": kundli_report.ascendant_nakshatra,
        "moon_sign": kundli_report.moon_sign,
        "moon_nakshatra": kundli_report.moon_nakshatra,
        "moon_pada": kundli_report.moon_pada,
        "sun_sign": kundli_report.sun_sign,
        "planets": planet_summary,
        "house_lords": house_lords,
        "d9_ascendant": charts.get("D9", {}).get("ascendant_sign", ""),
        "d10_ascendant": charts.get("D10", {}).get("ascendant_sign", ""),
        "yogas": yd.get("yogas", []),
        "doshas": yd.get("doshas", []),
        "sade_sati": yd.get("sade_sati", {}),
        "current_mahadasha": dasha.get("current_mahadasha", {}),
        "current_antardasha": dasha.get("current_antardasha", {}),
        "current_pratyantardasha": dasha.get("current_pratyantardasha", {}),
        "upcoming_mahadashas": dasha.get("upcoming_mahadashas", [])[:3],
        "current_transits": transits,
    }


def format_chart_prompt_block(chart: Optional[Dict[str, Any]]) -> str:
    if not chart:
        return "NO SAVED BIRTH CHART YET. Politely guide the user to generate or save their Kundli in 'My Kundli' (with birth date, exact time, and birth city) so you can analyze their exact houses, planets, and Vimshottari Dasha."

    p_lines = []
    for pname, p in chart["planets"].items():
        retro = " (R)" if p["retrograde"] else ""
        p_lines.append(
            f"- {pname}{retro}: {p['sign']} {p['degree']}° | House {p['house']} | {p['nakshatra']} Pada {p['pada']} | Dignity: {p['dignity']} | Aspects houses {p['aspects_houses']}"
        )

    h_lines = [
        f"H{h}: {info['sign']} (Lord: {info['lord']}, Planets: {info['occupants'] or ['Empty']})"
        for h, info in chart["house_lords"].items()
    ]
    y_lines = [f"{y['name']}: {'Present' if y['present'] else 'Absent'} ({y['explanation']})" for y in chart["yogas"]]
    d_lines = [f"{d['name']}: {d.get('severity', '')} ({d['explanation']})" for d in chart["doshas"]]
    cm = chart["current_mahadasha"]
    ca = chart["current_antardasha"]
    cp = chart.get("current_pratyantardasha") or {}

    return (
        f"USER CALCULATED VEDIC BIRTH CHART ({chart['ayanamsa']} Ayanamsa):\n"
        f"Name: {chart['name']}\n"
        f"Ascendant (Lagna): {chart['ascendant_sign']} ({chart['ascendant_nakshatra']})\n"
        f"Moon Sign (Rashi): {chart['moon_sign']} | Moon Nakshatra: {chart['moon_nakshatra']} Pada {chart['moon_pada']}\n"
        f"Sun Sign: {chart['sun_sign']}\n"
        f"D9 Navamsa Lagna: {chart['d9_ascendant']} | D10 Dashamsa Lagna: {chart['d10_ascendant']}\n"
        f"Planetary Positions:\n" + "\n".join(p_lines) + "\n"
        f"Houses & Lords:\n" + "; ".join(h_lines) + "\n"
        f"Yogas:\n" + "\n".join(y_lines) + "\n"
        f"Doshas:\n" + "\n".join(d_lines) + "\n"
        f"Current Vimshottari Dasha: {cm.get('planet')} Mahadasha ({cm.get('start_date')} to {cm.get('end_date')}) -> "
        f"{ca.get('planet')} Antardasha ({ca.get('start_date')} to {ca.get('end_date')}) -> "
        f"{cp.get('planet', '')} Pratyantardasha ({cp.get('start_date', '')} to {cp.get('end_date', '')})\n"
        f"Current Gochar Transits relative to Natal Moon: {chart['current_transits']}\n"
    )


def _describe_house_chain(chart: Dict[str, Any], house_num: int) -> str:
    h_info = chart["house_lords"][house_num]
    lord = h_info["lord"]
    lord_p = chart["planets"][lord]
    occ = ", ".join(h_info["occupants"]) if h_info["occupants"] else "konow graha nei (empty)"
    return f"H{house_num} ({h_info['sign']}, Lord {lord} bosheche H{lord_p['house']} {lord_p['sign']}-e [{lord_p['dignity']}], occupants: {occ})"


def _followup_question(lang: str, topic: str) -> str:
    followups = {
        "banglish": {
            "marriage": "Poroborti step-e ki tumi love vs arranged marriage, partner-er nature, naki Mangal Dosha o D9 Navamsa niye jante chao?",
            "love_relationship": "Tumi ki tomar partner-er Moon Rashi-r sathe Ashtakoota compatibility ba relationship-er upcoming Dasha window niye jante chao?",
            "career": "Tumi ki job switch, government/authority sector, business naki bidesh jawar jog niye bistarito analyze korate chao?",
            "finance": "Tumi ki current Dasha-te savings/property yog naki Dhana Yoga active korar traditional lifestyle upay niye jante chao?",
            "education": "Tumi ki higher studies, competitive exam ba bideshe porashonar Dasha timing check korte chao?",
            "astrology_yogas_doshas": "Tumi ki ei Yoga/Dosha-gulor provab tomar marriage, career naki finance-e kemon porbe sheta dekhte chao?",
            "personal": "Tumi ki specific vabe marriage, career, love life, finance naki current Dasha niye alada kore proshno korte chao?",
        },
        "bengali": {
            "marriage": "আপনি কি লাভ বনাম অ্যারেঞ্জড ম্যারেজ, জীবনসঙ্গীর প্রকৃতি বা নবাংশ (D9) বিশ্লেষণ নিয়ে আরও জানতে চান?",
            "love_relationship": "আপনি কি সম্পর্কের সামঞ্জস্য বা বর্তমান দশায় প্রেম-জীবনের গতিপ্রকৃতি নিয়ে আরও বিস্তারিত জানতে চান?",
            "career": "আপনি কি চাকরি পরিবর্তন, ব্যবসা, সরকারি কর্মযোগ নাকি বিদেশ যাত্রার যোগ নিয়ে বিস্তারিত দেখতে চান?",
            "finance": "আপনি কি ধন যোগ, সম্পত্তি নাকি বর্তমান দশার আর্থিক পরিকল্পনা নিয়ে আরও জানতে চান?",
        },
        "hindi": {
            "marriage": "क्या आप लव बनाम अरेंज मैरिज, जीवनसाथी के स्वभाव या नवमांश (D9) कुंडली के बारे में विस्तार से जानना चाहेंगे?",
            "love_relationship": "क्या आप अपने रिश्ते की अनुकूलता या वर्तमान दशा के भावनात्मक प्रभाव के बारे में जानना चाहेंगे?",
            "career": "क्या आप नौकरी बदलाव, व्यवसाय, सरकारी सेवा या विदेश करियर के योग के बारे में जानना चाहेंगे?",
            "finance": "क्या आप धन योग, संपत्ति या आगामी दशा के आर्थिक संकेतों पर विस्तार से जानना चाहेंगे?",
        },
        "hinglish": {
            "marriage": "Kya aap love vs arranged marriage, partner ke nature ya D9 Navamsa ke baare mein detail mein jaanna chahenge?",
            "love_relationship": "Kya aap partner compatibility ya current Dasha ke emotional trend ke baare mein aur poochhna chahenge?",
            "career": "Kya aap job change, business, government job ya foreign career yog ke baare mein aur jaanna chahenge?",
            "finance": "Kya aap savings, property yog ya upcoming Dasha ke financial impact par detail dekhna chahenge?",
        },
        "english": {
            "marriage": "Would you like to explore love vs. arranged marriage indicators, your D9 Navamsa chart, or partner compatibility next?",
            "love_relationship": "Would you like me to examine your 5th-7th house relationship dynamics or check 36-Guna compatibility with a partner?",
            "career": "Would you like to focus on job transitions, business prospects, government roles, or foreign career yogas next?",
            "finance": "Would you like a deeper look at wealth Dasha windows, property indicators (4th house), or traditional financial mindfulness?",
            "education": "Would you like to check upcoming Antardasha windows for exams, higher studies, or studying abroad?",
            "astrology_yogas_doshas": "Which life area would you like to connect these Yogas and Doshas to next—marriage, career, or finances?",
            "personal": "Would you like to dive deeper into your marriage, career, love life, finances, or upcoming Vimshottari Dasha periods?",
        },
    }
    lang_key = "banglish" if lang == "mixed_bengali_english" else ("hinglish" if lang == "mixed_hindi_english" else lang)
    lang_map = followups.get(lang_key, followups["english"])
    return lang_map.get(topic, lang_map.get("personal", followups["english"]["personal"]))


def generate_deterministic_vedic_response(
    user_message: str,
    response_lang: str,
    topic: str,
    sub_intents: Dict[str, bool],
    chart: Optional[Dict[str, Any]],
    turn_count: int = 0,
) -> str:
    """
    Produce a deeply chart-grounded, conversational Vedic astrology response in the exact target language
    whenever no external LLM key/Ollama is configured (or as fallback).
    """
    disclaimer = DISCLAIMERS.get(response_lang, DISCLAIMERS["english"])

    if not chart:
        no_chart_msgs = {
            "banglish": (
                "Tomar proshno-ta ami bujhte perechi! Kintu sothik Vedic interpretation dite gele tomar exact birth details "
                "(Date of Birth, exact Time, ebong Birth City) dorkar. 'My Kundli' section-e giye tomar Kundli generate o save korle "
                "ami tomar Lagna, Moon Sign (Rashi), House Lords, Venus/Jupiter/Saturn placement ebong current Vimshottari Mahadasha "
                "check kore personalized vabe bolte parbo."
            ),
            "bengali": (
                "আপনার প্রশ্নটি আমি বুঝতে পেরেছি! তবে সঠিক বৈদিক জ্যোতিষ বিশ্লেষণের জন্য আপনার জন্ম তারিখ, সঠিক সময় এবং জন্মস্থান প্রয়োজন। "
                "'My Kundli' অংশে গিয়ে আপনার কুণ্ডলী তৈরি ও সেভ করলে আমি আপনার লগ্ন, রাশি, গ্রহ-অবস্থান ও বর্তমান মহাদশা দেখে বিস্তারিত বলতে পারব।"
            ),
            "hindi": (
                "मैं आपका प्रश्न समझ गया हूँ। सटीक वैदिक ज्योतिष विश्लेषण के लिए आपकी जन्म तिथि, सही समय और जन्म स्थान आवश्यक है। "
                "कृपया 'My Kundli' में जाकर अपनी कुंडली बनाएं और सेव करें, ताकि मैं आपके लग्न, राशि, ग्रह स्थिति और वर्तमान महादशा के आधार पर उत्तर दे सकूं।"
            ),
            "hinglish": (
                "Main aapka sawal samajh gaya hoon! Sahi Vedic analysis ke liye aapke exact birth details (date, time aur birth city) zaroori hain. "
                "'My Kundli' mein jaakar apna Kundli generate aur save karein, phir main aapke Lagna, Moon sign, house lords aur current Dasha dekh kar personal analysis de paunga."
            ),
            "mixed_bengali_english": (
                "Tomar question-ta clear! Exact Vedic chart analysis dite hole tomar birth date, exact time ar birth city dorkar. "
                "Please 'My Kundli' page-e giye tomar Kundli generate koro, tahole ami tomar actual planetary positions ebong current Mahadasha dekhe explain korte parbo."
            ),
            "mixed_hindi_english": (
                "Aapka question samajh aa gaya! Exact Vedic chart interpretation ke liye 'My Kundli' mein apni birth details (DOB, time, city) add karke chart save karein, "
                "tab main aapke actual houses, planets aur Vimshottari Dasha ke hisab se detailed reasoning de sakunga."
            ),
            "english": (
                "I understand your question clearly. To provide a genuinely personalized Vedic interpretation rather than generic statements, "
                "please generate and save your birth chart in 'My Kundli' (with your birth date, exact time, and birth city). Once saved, I will analyze your exact Ascendant, planetary placements, Nakshatras, Yogas, and running Vimshottari Dasha."
            ),
        }
        return f"{no_chart_msgs.get(response_lang, no_chart_msgs['english'])}\n\n{disclaimer}"

    planets = chart["planets"]
    h_lords = chart["house_lords"]
    cm = chart["current_mahadasha"]
    ca = chart["current_antardasha"]
    maha_planet = cm.get("planet", "")
    antar_planet = ca.get("planet", "")
    maha_dates = f"{cm.get('start_date', '')} – {cm.get('end_date', '')}"
    antar_dates = f"{ca.get('start_date', '')} – {ca.get('end_date', '')}"

    h7 = h_lords[7]
    h7_lord = h7["lord"]
    h7_lord_house = planets[h7_lord]["house"]
    h5 = h_lords[5]
    h5_lord = h5["lord"]
    h5_lord_house = planets[h5_lord]["house"]
    h10 = h_lords[10]
    h10_lord = h10["lord"]
    h10_lord_house = planets[h10_lord]["house"]
    h2 = h_lords[2]
    h11 = h_lords[11]
    h9 = h_lords[9]
    h4 = h_lords[4]

    venus = planets["Venus"]
    jupiter = planets["Jupiter"]
    saturn = planets["Saturn"]
    mars = planets["Mars"]
    mercury = planets["Mercury"]
    sun = planets["Sun"]
    moon = planets["Moon"]
    rahu = planets["Rahu"]

    mangal = next((d for d in chart["doshas"] if "Mangal" in d["name"]), {})
    sade_sati = chart.get("sade_sati", {})
    present_yogas = [y["name"] for y in chart["yogas"] if y.get("present")]
    jup_transit = chart["current_transits"].get("Jupiter", {})
    sat_transit = chart["current_transits"].get("Saturn", {})
    pratyantar = chart.get("current_pratyantardasha") or {}
    pratyantar_note = (
        f"{pratyantar.get('planet')} Pratyantardasha ({pratyantar.get('start_date')} – {pratyantar.get('end_date')})"
        if pratyantar.get("planet")
        else ""
    )
    extra_layer_bn = (
        f"\n• Micro-Timing (Pratyantardasha) & Aspects: Bortomane {pratyantar_note} ebong {h7_lord} ({planets[h7_lord]['nakshatra']} Nakshatra) active royechhe."
        if turn_count > 0 and pratyantar_note
        else ""
    )
    extra_layer_en = (
        f"\n• Deeper Chart Context: Active sub-sub period is {pratyantar_note}, and Transit Saturn in {sat_transit.get('sign', '')} ({sat_transit.get('house_from_moon', '')}th from Natal Moon) sets the pacing."
        if turn_count > 0 and pratyantar_note
        else ""
    )
    followup = _followup_question(response_lang, topic)

    # Marriage analysis
    love_link = (
        h5_lord_house in (7, 11)
        or h7_lord_house in (5, 11)
        or h5_lord == h7_lord
        or venus["house"] in (5, 7)
        or rahu["house"] in (5, 7)
    )
    marriage_style_bn = (
        "5th o 7th house/lord ba Venus/Rahu-r moddhe connection thakay love marriage ba personal choice-er strong jog dekha jay"
        if love_link
        else "5th ebong 7th lord-er traditional separation o Jupiter/family houses-er provab beshi thakay arranged ba family-assisted marriage-er somvabona beshi"
    )
    marriage_style_en = (
        "connections between the 5th house/lord, 7th house/lord, Venus, or Rahu indicate inclinations toward a self-chosen / love marriage"
        if love_link
        else "traditional house separation and Jupiterian/family-house patterns lean more toward an arranged or family-supported match"
    )

    if response_lang in ("banglish", "mixed_bengali_english"):
        if topic == "marriage":
            if sub_intents.get("love_vs_arranged"):
                body = (
                    f"Tomar birth chart ({chart['ascendant_sign']} Lagna, {chart['moon_sign']} Rashi) dekhe love vs arranged marriage-er byakhya:\n"
                    f"• 5th House ({h5['sign']}) er lord {h5_lord} bosheche House {h5_lord_house}-e, ebong 7th House ({h7['sign']}) er lord {h7_lord} bosheche House {h7_lord_house}-e.\n"
                    f"• Venus (Shukra) ache House {venus['house']} ({venus['sign']}, {venus['dignity']}), ar Jupiter ache House {jupiter['house']} ({jupiter['sign']}).\n"
                    f"• Analysis: Tomar chart-e {marriage_style_bn}. D9 Navamsa Lagna holo {chart['d9_ascendant']}.\n"
                    f"• Mangal Dosha status: {mangal.get('severity', 'None')} ({mangal.get('explanation', '')}).\n"
                    f"• Current Dasha: {maha_planet} Mahadasha ({maha_dates}) o {antar_planet} Antardasha ({antar_dates}) cholche."
                )
            elif sub_intents.get("spouse"):
                body = (
                    f"Tomar 7th House ebong life partner compatibility niye chart-grounded analysis:\n"
                    f"• 7th House ({h7['sign']}): Lord {h7_lord} bosheche House {h7_lord_house}-e ({planets[h7_lord]['sign']}, {planets[h7_lord]['dignity']}); occupants: {h7['occupants'] or ['Empty']}.\n"
                    f"• Venus (relationship karaka): House {venus['house']} ({venus['sign']}, {venus['dignity']}) | Jupiter (wisdom & harmony): House {jupiter['house']} ({jupiter['sign']}).\n"
                    f"• Moon Rashi {chart['moon_sign']} ({chart['moon_nakshatra']}) emotional bonding ebong D9 Navamsa Lagna ({chart['d9_ascendant']}) partnership depth-ke nirdesh kore.\n"
                    f"• Mangal Dosha: {mangal.get('severity', 'None')}. Specific dujoner chart match korar jonno 'Kundli Matching' (36-Guna Ashtakoota) check korte paro!"
                )
            else:
                body = (
                    f"Tomar marriage timing o relationship analyze korar jonno tomar actual chart-er 7th House, Venus, Jupiter ebong Dasha check korlam:\n"
                    f"• Lagna: {chart['ascendant_sign']} | Moon Rashi: {chart['moon_sign']} ({chart['moon_nakshatra']} Pada {chart['moon_pada']}).\n"
                    f"• 7th House ({h7['sign']}): Occupants {h7['occupants'] or ['Empty']}, 7th Lord {h7_lord} bosheche House {h7_lord_house}-e ({planets[h7_lord]['sign']}, {planets[h7_lord]['dignity']}).\n"
                    f"• Venus (karaka): House {venus['house']} ({venus['sign']}, {venus['dignity']}). Jupiter: House {jupiter['house']} ({jupiter['sign']}).\n"
                    f"• Current Dasha: {maha_planet} Mahadasha ({maha_dates}) er moddhe {antar_planet} Antardasha ({antar_dates}) cholche. "
                    f"Transit Jupiter ({jup_transit.get('sign', '')}, Moon theke {jup_transit.get('house_from_moon', '')}th) jokhon 7th house ba 7th lord-ke aspect kore tokhon marriage-er favourable window toiri hoy.\n"
                    f"• Mangal Dosha: {mangal.get('severity', 'None')}."
                )
        elif topic == "love_relationship":
            body = (
                f"Tomar love life o relationship-er jonno 5th House, Venus, Moon ebong 7th House-er jog analyze korlam:\n"
                f"• 5th House (Romance & attraction - {h5['sign']}): Lord {h5_lord} bosheche House {h5_lord_house}-e ({planets[h5_lord]['dignity']}); occupants: {h5['occupants'] or ['Empty']}.\n"
                f"• Venus (Prem-er karaka): House {venus['house']} ({venus['sign']}, {venus['nakshatra']} Nakshatra, {venus['dignity']}).\n"
                f"• Moon ({chart['moon_sign']}, {chart['moon_nakshatra']}): Emotional bonding o communication style nirdesh kore; 5th-7th connection: {marriage_style_bn}.\n"
                f"• Current Dasha: {maha_planet} Mahadasha – {antar_planet} Antardasha ({antar_dates}).{extra_layer_bn}"
            )
        elif topic == "career":
            foreign_ind = h10_lord_house in (9, 12) or h9["lord"] == h10_lord or rahu["house"] in (9, 10, 12) or sun["house"] in (9, 12)
            govt_ind = sun["house"] in (1, 9, 10, 11) or sun["dignity"] in ("Exalted", "Own Sign") or mars["house"] == 10
            body = (
                f"Tomar career analyze korar jonno tomar actual chart-er 10th House, 10th Lord, Saturn, Sun ebong D10 Dashamsa check korlam:\n"
                f"• 10th House ({h10['sign']}): Occupants {h10['occupants'] or ['Empty']}; 10th Lord {h10_lord} bosheche House {h10_lord_house}-e ({planets[h10_lord]['sign']}, {planets[h10_lord]['dignity']}).\n"
                f"• Saturn (Karmakaraka): House {saturn['house']} ({saturn['sign']}, {saturn['dignity']}). Sun: House {sun['house']} ({sun['sign']}, {sun['dignity']}).\n"
                f"• D10 Dashamsa Lagna: {chart['d10_ascendant']}.\n"
                f"• Current Dasha: {maha_planet} Mahadasha ({maha_dates}) -> {antar_planet} Antardasha ({antar_dates}).\n"
                + (
                    f"• Bidesh / Foreign Career Jog: Tomar 9th/12th/10th house ba Rahu-r placement-e foreign-connection-er kichu traditional jog dekha jay.\n"
                    if sub_intents.get("foreign") or foreign_ind
                    else ""
                )
                + (
                    f"• Govt / Authority Sector: Sun/Mars/10th house-er position leadership ba structured administrative sector-e support dekhay.\n"
                    if sub_intents.get("govt_job") or govt_ind
                    else ""
                )
            )
        elif topic == "finance":
            body = (
                f"Tomar chart ({chart['ascendant_sign']} Lagna) onujayi finance o wealth yog-er byakhya:\n"
                f"• 2nd House (Dhana/Savings - {h2['sign']}): Lord {h2['lord']} bosheche House {planets[h2['lord']]['house']}-e ({planets[h2['lord']]['dignity']}).\n"
                f"• 11th House (Labha/Gains - {h11['sign']}): Lord {h11['lord']} bosheche House {planets[h11['lord']]['house']}-e ({planets[h11['lord']]['dignity']}).\n"
                f"• Jupiter (Wealth karaka) ache House {jupiter['house']} ({jupiter['sign']}) ebong Venus ache House {venus['house']} ({venus['sign']}).\n"
                f"• Active Yogas: {', '.join(present_yogas) if present_yogas else 'Balanced planetary distribution'}.\n"
                f"• Current {maha_planet} Mahadasha ({maha_dates}) & {antar_planet} Antardasha ({antar_dates}) financial discipline o steady growth-er upor prophab fele."
            )
        elif topic == "education":
            body = (
                f"Tomar education o higher studies-er chart analysis:\n"
                f"• 4th House ({h4['sign']}) lord {h4['lord']} bosheche House {planets[h4['lord']]['house']}-e; 5th House ({h5['sign']}) lord {h5_lord} ache House {h5_lord_house}-e.\n"
                f"• Mercury (Budha - intellect): House {mercury['house']} ({mercury['sign']}, {mercury['dignity']}). Jupiter (wisdom): House {jupiter['house']} ({jupiter['sign']}).\n"
                f"• 9th House ({h9['sign']}) higher studies/foreign study indicator: Lord {h9['lord']} in House {planets[h9['lord']]['house']}.\n"
                f"• Current Dasha: {maha_planet} Mahadasha – {antar_planet} Antardasha."
            )
        elif topic == "astrology_yogas_doshas":
            yoga_txt = ", ".join(present_yogas) if present_yogas else "No major classical Yoga active"
            dosha_txt = "; ".join(f"{d['name']}: {d.get('severity', '')}" for d in chart["doshas"])
            body = (
                f"Tomar Kundli-r mul Vedic porichoy:\n"
                f"• Ascendant (Lagna): {chart['ascendant_sign']} ({chart['ascendant_nakshatra']})\n"
                f"• Moon Sign (Rashi): {chart['moon_sign']} | Birth Nakshatra: {chart['moon_nakshatra']} (Pada {chart['moon_pada']})\n"
                f"• Sun Sign: {chart['sun_sign']}\n"
                f"• Current Vimshottari Dasha: {maha_planet} Mahadasha ({maha_dates}) -> {antar_planet} Antardasha ({antar_dates})\n"
                f"• Active Yogas: {yoga_txt}\n"
                f"• Doshas & Sade Sati: {dosha_txt} | Sade Sati: {sade_sati.get('phase', 'Not Active')} (Transit Saturn: {sat_transit.get('sign', '')})."
            )
        else:
            body = (
                f"Tomar {chart['ascendant_sign']} Lagna ebong {chart['moon_sign']} Rashi ({chart['moon_nakshatra']} Nakshatra) chart-er sarbik analysis:\n"
                f"• Lagna Lord {h_lords[1]['lord']} bosheche House {planets[h_lords[1]['lord']]['house']}-e ({planets[h_lords[1]['lord']]['sign']}).\n"
                f"• Current Running Dasha: {maha_planet} Mahadasha ({maha_dates}) -> {antar_planet} Antardasha ({antar_dates}).\n"
                f"• Active Yogas: {', '.join(present_yogas) if present_yogas else 'Steady balanced chart'} | Sade Sati: {sade_sati.get('phase', 'Not Active')}.\n"
                f"• Transit Jupiter ({jup_transit.get('sign', '')}, Moon theke {jup_transit.get('house_from_moon', '')}th) ebong Saturn ({sat_transit.get('sign', '')}) tomar bortoman somoyer mul energy guide korche.\n"
                f"Tumi chaile specific vabe biye, chakri, porashona ba taka-poisha niye alada kore jiggesh korte paro!"
            )
        return f"{body}{extra_layer_bn if topic != 'love_relationship' else ''}\n\n{followup}\n\n{disclaimer}"

    if response_lang == "bengali":
        if topic == "marriage":
            body = (
                f"আপনার জন্মকুণ্ডলী ({chart['ascendant_sign']} লগ্ন, {chart['moon_sign']} রাশি) অনুযায়ী বিবাহ ও সম্পর্ক বিশ্লেষণ:\n"
                f"• সপ্তম ভাব ({h7['sign']}): সপ্তম পতি {h7_lord} অবস্থান করছেন {h7_lord_house} নং ভাবে ({planets[h7_lord]['sign']}, {planets[h7_lord]['dignity']})। পঞ্চম পতি {h5_lord} আছেন {h5_lord_house} নং ভাবে।\n"
                f"• শুক্র {venus['house']} নং ভাবে ({venus['sign']}, {venus['dignity']}) এবং বৃহস্পতি {jupiter['house']} নং ভাবে অবস্থিত। নবাংশ (D9) লগ্ন: {chart['d9_ascendant']}।\n"
                f"• বর্তমান বিংশোত্তরী দশা: {maha_planet} মহাদশা ({maha_dates}) ও {antar_planet} অন্তর্দশা ({antar_dates})।\n"
                f"• মাঙ্গলিক দোষ: {mangal.get('severity', 'None')} ({mangal.get('explanation', '')})।"
            )
        elif topic == "love_relationship":
            body = (
                f"আপনার প্রেম ও সম্পর্ক বিশ্লেষণ (পঞ্চম ও সপ্তম ভাব):\n"
                f"• পঞ্চম পতি {h5_lord} আছেন {h5_lord_house} নং ভাবে ({planets[h5_lord]['dignity']}) এবং শুক্র {venus['house']} নং ভাবে ({venus['sign']}, {venus['dignity']})।\n"
                f"• চন্দ্র রাশি {chart['moon_sign']} ({chart['moon_nakshatra']}) এবং বর্তমান {maha_planet}–{antar_planet} দশা সম্পর্কের আবেগ ও বোঝাপড়া নির্দেশ করে।"
            )
        elif topic == "career":
            body = (
                f"আপনার কর্ম ও ক্যারিয়ার বিশ্লেষণ ({chart['ascendant_sign']} লগ্ন):\n"
                f"• দশম ভাব ({h10['sign']}): দশম পতি {h10_lord} অবস্থান করছেন {h10_lord_house} নং ভাবে ({planets[h10_lord]['dignity']}); শনি {saturn['house']} নং ভাবে এবং সূর্য {sun['house']} নং ভাবে।\n"
                f"• দশমাংশ (D10) লগ্ন: {chart['d10_ascendant']}।\n"
                f"• বর্তমান দশা: {maha_planet} মহাদশা ({maha_dates}) ও {antar_planet} অন্তর্দশা ({antar_dates})।"
            )
        elif topic == "finance":
            body = (
                f"আপনার অর্থ ও সম্পদ যোগ বিশ্লেষণ:\n"
                f"• দ্বিতীয় ভাব (ধন - {h2['sign']}) পতি {h2['lord']} আছেন {planets[h2['lord']]['house']} নং ভাবে; একাদশ ভাব (আয় - {h11['sign']}) পতি {h11['lord']} আছেন {planets[h11['lord']]['house']} নং ভাবে।\n"
                f"• বৃহস্পতি {jupiter['house']} নং ভাবে ({jupiter['dignity']})। সক্রিয় যোগ: {', '.join(present_yogas) if present_yogas else 'সাধারণ গ্রহ-সমন্বয়'}।\n"
                f"• বর্তমান দশা: {maha_planet} মহাদশা – {antar_planet} অন্তর্দশা।"
            )
        else:
            body = (
                f"আপনার জন্মকুণ্ডলী ({chart['ascendant_sign']} লগ্ন, {chart['moon_sign']} রাশি, {chart['moon_nakshatra']} নক্ষত্র পদ {chart['moon_pada']}) অনুযায়ী বিশ্লেষণ:\n"
                f"• বর্তমান বিংশোত্তরী দশা: {maha_planet} মহাদশা ({maha_dates}) এবং {antar_planet} অন্তর্দশা ({antar_dates}) চলছে।\n"
                f"• সপ্তম ভাব ({h7['sign']}): পতি {h7_lord} ({h7_lord_house} নং ভাব) | দশম ভাব ({h10['sign']}): পতি {h10_lord} ({h10_lord_house} নং ভাব)।\n"
                f"• সক্রিয় যোগ: {', '.join(present_yogas) if present_yogas else 'সুষম গ্রহ অবস্থান'} | মাঙ্গলিক দোষ: {mangal.get('severity', 'None')} | সাড়েসাতি: {sade_sati.get('phase', 'Not Active')}।"
            )
        return f"{body}\n\n{followup}\n\n{disclaimer}"

    if response_lang == "hindi":
        if topic == "marriage":
            body = (
                f"आपकी वास्तविक कुंडली ({chart['ascendant_sign']} लग्न, {chart['moon_sign']} राशि) के अनुसार विवाह विश्लेषण:\n"
                f"• सप्तम भाव ({h7['sign']}): सप्तमेश {h7_lord} भाव {h7_lord_house} ({planets[h7_lord]['dignity']}) में हैं; पंचमेश {h5_lord} भाव {h5_lord_house} में हैं।\n"
                f"• शुक्र भाव {venus['house']} ({venus['sign']}, {venus['dignity']}) तथा बृहस्पति भाव {jupiter['house']} में हैं। नवमांश (D9) लग्न: {chart['d9_ascendant']}।\n"
                f"• वर्तमान दशा: {maha_planet} महादशा ({maha_dates}) व {antar_planet} अंतर्दशा ({antar_dates})। मंगल दोष: {mangal.get('severity', 'None')}।"
            )
        elif topic == "love_relationship":
            body = (
                f"आपकी कुंडली के अनुसार प्रेम और संबंध विश्लेषण (पंचम व सप्तम भाव):\n"
                f"• पंचमेश {h5_lord} भाव {h5_lord_house} में हैं और शुक्र भाव {venus['house']} ({venus['sign']}, {venus['dignity']}) में स्थित हैं।\n"
                f"• चंद्र राशि {chart['moon_sign']} ({chart['moon_nakshatra']}) तथा वर्तमान {maha_planet}–{antar_planet} दशा भावनात्मक तालमेल दर्शाती है।"
            )
        elif topic == "career":
            body = (
                f"आपकी कुंडली के अनुसार करियर और कार्य क्षेत्र विश्लेषण:\n"
                f"• दशम भाव ({h10['sign']}): दशमेश {h10_lord} भाव {h10_lord_house} में स्थित हैं; शनि भाव {saturn['house']} और सूर्य भाव {sun['house']} में हैं।\n"
                f"• दशमांश (D10) लग्न: {chart['d10_ascendant']}। वर्तमान दशा: {maha_planet} महादशा – {antar_planet} अंतर्दशा।"
            )
        elif topic == "finance":
            body = (
                f"आपकी कुंडली के धन व आर्थिक योग:\n"
                f"• द्वितीयेश {h2['lord']} भाव {planets[h2['lord']]['house']} में और एकादशेश {h11['lord']} भाव {planets[h11['lord']]['house']} में स्थित हैं।\n"
                f"• बृहस्पति भाव {jupiter['house']} ({jupiter['dignity']}) में हैं। सक्रिय योग: {', '.join(present_yogas) if present_yogas else 'संतुलित ग्रह स्थिति'}।"
            )
        else:
            body = (
                f"आपकी वास्तविक कुंडली ({chart['ascendant_sign']} लग्न, {chart['moon_sign']} राशि, {chart['moon_nakshatra']} नक्षत्र पद {chart['moon_pada']}) के अनुसार वैदिक विश्लेषण:\n"
                f"• वर्तमान विंशोत्तरी दशा: {maha_planet} महादशा ({maha_dates}) और {antar_planet} अंतर्दशा ({antar_dates}) चल रही है।\n"
                f"• विवाह (सप्तम भाव - {h7['sign']}): सप्तमेश {h7_lord} भाव {h7_lord_house} में; करियर (दशम भाव - {h10['sign']}): दशमेश {h10_lord} भाव {h10_lord_house} में।\n"
                f"• योग व दोष: {', '.join(present_yogas) if present_yogas else 'संतुलित ग्रह स्थिति'} | मंगल दोष: {mangal.get('severity', 'None')} | साढ़ेसाती: {sade_sati.get('phase', 'Not Active')}।"
            )
        return f"{body}\n\n{followup}\n\n{disclaimer}"

    if response_lang in ("hinglish", "mixed_hindi_english"):
        if topic == "marriage":
            body = (
                f"Aapki actual Kundli ({chart['ascendant_sign']} Lagna, {chart['moon_sign']} Rashi) ke hisab se marriage aur compatibility analysis:\n"
                f"• 7th House ({h7['sign']}): 7th Lord {h7_lord} House {h7_lord_house} ({planets[h7_lord]['dignity']}) mein sthit hai; 5th Lord {h5_lord} House {h5_lord_house} mein hai.\n"
                f"• Venus House {venus['house']} ({venus['sign']}, {venus['dignity']}) aur Jupiter House {jupiter['house']} mein hai. D9 Navamsa Lagna: {chart['d9_ascendant']}.\n"
                f"• Love vs Arranged hint: Chart ke {marriage_style_en}. Mangal Dosha: {mangal.get('severity', 'None')}.\n"
                f"• Current Dasha: {maha_planet} Mahadasha ({maha_dates}) -> {antar_planet} Antardasha ({antar_dates})."
            )
        elif topic == "love_relationship":
            body = (
                f"Aapki Kundli ke 5th House, Venus aur Moon ke hisab se love aur relationship analysis:\n"
                f"• 5th Lord {h5_lord} House {h5_lord_house} mein hai aur Venus House {venus['house']} ({venus['sign']}, {venus['dignity']}) mein sthit hai.\n"
                f"• Moon Rashi {chart['moon_sign']} ({chart['moon_nakshatra']}) aur {maha_planet}–{antar_planet} Dasha relationship dynamics dikhati hai."
            )
        elif topic == "career":
            body = (
                f"Aapki Kundli ke 10th House aur Dasha ke hisab se career analysis:\n"
                f"• 10th House ({h10['sign']}): 10th Lord {h10_lord} House {h10_lord_house} ({planets[h10_lord]['dignity']}) mein hai; Saturn House {saturn['house']} aur Sun House {sun['house']} mein hai.\n"
                f"• D10 Dashamsa Lagna: {chart['d10_ascendant']}. Current Dasha: {maha_planet} Mahadasha ({maha_dates}) -> {antar_planet} Antardasha ({antar_dates})."
            )
        elif topic == "finance":
            body = (
                f"Aapki Kundli ke 2nd aur 11th House ke hisab se financial prospects:\n"
                f"• 2nd Lord {h2['lord']} House {planets[h2['lord']]['house']} mein aur 11th Lord {h11['lord']} House {planets[h11['lord']]['house']} mein hai.\n"
                f"• Jupiter House {jupiter['house']} ({jupiter['dignity']}) aur Venus House {venus['house']} mein hai. Active Yogas: {', '.join(present_yogas) if present_yogas else 'Balanced'}."
            )
        else:
            body = (
                f"Aapki actual Kundli ({chart['ascendant_sign']} Lagna, {chart['moon_sign']} Rashi, {chart['moon_nakshatra']} Nakshatra) ke hisab se Vedic analysis:\n"
                f"• Current Dasha: {maha_planet} Mahadasha ({maha_dates}) aur {antar_planet} Antardasha ({antar_dates}) chal rahi hai.\n"
                f"• 7th Lord {h7_lord} House {h7_lord_house} mein aur 10th Lord {h10_lord} House {h10_lord_house} mein sthit hai.\n"
                f"• Active Yogas: {', '.join(present_yogas) if present_yogas else 'Balanced chart'} | Sade Sati: {sade_sati.get('phase', 'Not Active')}."
            )
        return f"{body}\n\n{followup}\n\n{disclaimer}"

    # Default English response
    if topic == "marriage":
        detail = (
            f"• 7th House ({h7['sign']}): Occupants {h7['occupants'] or ['Empty']}; 7th Lord {h7_lord} is placed in House {h7_lord_house} ({planets[h7_lord]['sign']}, {planets[h7_lord]['dignity']}).\n"
            f"• 5th House ({h5['sign']}): 5th Lord {h5_lord} in House {h5_lord_house}. Venus is in House {venus['house']} ({venus['sign']}, {venus['dignity']}), and Jupiter is in House {jupiter['house']} ({jupiter['sign']}).\n"
            f"• Marriage Pattern: Your chart shows {marriage_style_en}. D9 Navamsa Lagna is {chart['d9_ascendant']}.\n"
            f"• Mangal Dosha: {mangal.get('severity', 'None')} ({mangal.get('explanation', '')}).\n"
            f"• Current Dasha & Transits: {maha_planet} Mahadasha ({maha_dates}) -> {antar_planet} Antardasha ({antar_dates}); Transit Jupiter is in {jup_transit.get('sign', '')} ({jup_transit.get('house_from_moon', '')}th from Moon)."
        )
    elif topic == "love_relationship":
        detail = (
            f"• 5th House ({h5['sign']}): 5th Lord {h5_lord} sits in House {h5_lord_house} ({planets[h5_lord]['dignity']}); occupants {h5['occupants'] or ['Empty']}.\n"
            f"• Venus (affection & bonding): House {venus['house']} ({venus['sign']}, {venus['nakshatra']}, {venus['dignity']}).\n"
            f"• Emotional Rhythm: Moon in {chart['moon_sign']} ({chart['moon_nakshatra']}); {marriage_style_en}.\n"
            f"• Running Dasha: {maha_planet} Mahadasha -> {antar_planet} Antardasha ({antar_dates})."
        )
    elif topic == "career":
        detail = (
            f"• 10th House ({h10['sign']}): Occupants {h10['occupants'] or ['Empty']}; 10th Lord {h10_lord} resides in House {h10_lord_house} ({planets[h10_lord]['sign']}, {planets[h10_lord]['dignity']}).\n"
            f"• Saturn (Karmakaraka): House {saturn['house']} ({saturn['sign']}, {saturn['dignity']}). Sun: House {sun['house']} ({sun['sign']}, {sun['dignity']}).\n"
            f"• D10 Dashamsa Lagna: {chart['d10_ascendant']}.\n"
            f"• Active Dasha: {maha_planet} Mahadasha ({maha_dates}) -> {antar_planet} Antardasha ({antar_dates})."
        )
    elif topic == "finance":
        detail = (
            f"• 2nd House ({h2['sign']}): Lord {h2['lord']} in House {planets[h2['lord']]['house']} ({planets[h2['lord']]['dignity']}).\n"
            f"• 11th House ({h11['sign']}): Lord {h11['lord']} in House {planets[h11['lord']]['house']} ({planets[h11['lord']]['dignity']}).\n"
            f"• Jupiter in House {jupiter['house']} ({jupiter['dignity']}) & Venus in House {venus['house']}.\n"
            f"• Active Yogas: {', '.join(present_yogas) if present_yogas else 'No specific Raj/Dhana Yoga detected'}."
        )
    else:
        detail = (
            f"• Ascendant (Lagna): {chart['ascendant_sign']} | Moon Rashi: {chart['moon_sign']} ({chart['moon_nakshatra']} Pada {chart['moon_pada']}) | Sun: {chart['sun_sign']}.\n"
            f"• Running Vimshottari Dasha: {maha_planet} Mahadasha ({maha_dates}) -> {antar_planet} Antardasha ({antar_dates}).\n"
            f"• Yogas: {', '.join(present_yogas) if present_yogas else 'None prominent'} | Sade Sati: {sade_sati.get('phase', 'Not Active')}.\n"
            f"• Live Transits: Jupiter in {jup_transit.get('sign', '')}, Saturn in {sat_transit.get('sign', '')}."
        )

    return f"Based on your calculated Vedic birth chart ({chart['ascendant_sign']} Lagna, {chart['moon_sign']} Moon):\n{detail}{extra_layer_en}\n\n{followup}\n\n{disclaimer}"
