"""AI Palmistry (Hastarekha Shastra) Image Feature & Line Reading Engine."""
from __future__ import annotations

import io
from typing import Any, Dict, Optional

import numpy as np
from PIL import Image, ImageFilter

HAND_SHAPE_TRAITS = {
    "Fire": "Square/broad palm with shorter fingers — energetic, pioneering, intuitive, and action-oriented.",
    "Earth": "Square palm with shorter fingers and firm lines — grounded, practical, dependable, and steady builder.",
    "Air": "Square/rectangular palm with long fingers — analytical, communicative, curious, and intellectually sharp.",
    "Water": "Long palm with long slender fingers — deeply empathetic, imaginative, artistic, and emotionally perceptive.",
}

LINE_MEANINGS = {
    "heart_line": {
        "deep_curved": "Expressive, warm emotional nature who values heartfelt connection and openness.",
        "straight_balanced": "Thoughtful and steady in affection, balancing emotion with practical commitment.",
        "chained_soft": "Sensitive and deeply responsive to relationship atmosphere; benefits from clear emotional communication.",
    },
    "head_line": {
        "long_clear": "Strong concentration, structured analytical judgment, and methodical problem-solving.",
        "sloping_creative": "Imaginative, intuitive thinker suited to creative, strategic, or advisory paths.",
        "short_practical": "Direct, action-focused mindset that prefers real-world results over abstract complexity.",
    },
    "life_line": {
        "wide_sweeping": "Traditionally linked with vitality, resilience, curiosity, and readiness for new environments.",
        "deep_steady": "Consistent stamina, grounded routine orientation, and steady recovery from challenges.",
        "faint_delicate": "Sensitive constitution that thrives best with balanced rest, mindfulness, and disciplined habits.",
    },
    "fate_line": {
        "strong_vertical": "Clear sense of vocation, structured career milestones, and steady responsibility.",
        "shifting_branched": "Dynamic career evolution with opportunities across multiple disciplines or pivots.",
        "subtle_absent": "Self-directed path driven more by personal freedom and adaptability than rigid institutions.",
    },
}


def analyze_palm_image_bytes(image_bytes: bytes) -> Dict[str, Any]:
    """Extract objective visual descriptors (aspect ratio, luminance, edge density) from uploaded palm image."""
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    w, h = img.size
    gray = img.convert("L").resize((256, 256))
    arr = np.asarray(gray, dtype=np.float32)
    edges = np.asarray(gray.filter(ImageFilter.FIND_EDGES), dtype=np.float32)

    brightness = float(arr.mean())
    contrast = float(arr.std())
    ridge_density = float((edges > 32).mean())

    inferred_shape = "Water" if h > w * 1.15 else ("Earth" if contrast > 42 else "Air")
    return {
        "width": w,
        "height": h,
        "mean_brightness": round(brightness, 2),
        "contrast": round(contrast, 2),
        "line_edge_density": round(ridge_density, 4),
        "suggested_hand_shape": inferred_shape,
    }


def interpret_palmistry(
    hand_side: str,
    hand_shape: str,
    heart_line: str,
    head_line: str,
    life_line: str,
    fate_line: str,
    dominant_mount: str,
    image_metrics: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    shape_desc = HAND_SHAPE_TRAITS.get(hand_shape, HAND_SHAPE_TRAITS["Earth"])
    heart_desc = LINE_MEANINGS["heart_line"].get(heart_line, LINE_MEANINGS["heart_line"]["deep_curved"])
    head_desc = LINE_MEANINGS["head_line"].get(head_line, LINE_MEANINGS["head_line"]["long_clear"])
    life_desc = LINE_MEANINGS["life_line"].get(life_line, LINE_MEANINGS["life_line"]["wide_sweeping"])
    fate_desc = LINE_MEANINGS["fate_line"].get(fate_line, LINE_MEANINGS["fate_line"]["strong_vertical"])

    mount_notes = {
        "Jupiter": "Mount of Jupiter (index base) highlights leadership ethos, mentorship, and dignified ambition.",
        "Saturn": "Mount of Saturn (middle finger base) reflects patience, responsibility, and structured perseverance.",
        "Sun": "Mount of Apollo/Sun (ring finger base) indicates creative recognition and expressive confidence.",
        "Mercury": "Mount of Mercury (little finger base) aligns with business acumen, communication, and adaptability.",
        "Venus": "Mount of Venus (thumb base) symbolizes warmth, vitality, hospitality, and appreciation of beauty.",
        "Moon": "Mount of Moon (outer lower palm) signifies imagination, travel interest, and deep intuition.",
    }
    mount_desc = mount_notes.get(dominant_mount, mount_notes["Jupiter"])

    visual_note = ""
    if image_metrics:
        visual_note = (
            f"Uploaded {hand_side} palm photo analyzed ({image_metrics['width']}×{image_metrics['height']}px, "
            f"edge density {image_metrics['line_edge_density']}). "
        )

    interpretation = (
        f"{visual_note}Traditional Hastarekha Shastra summary for your {hand_side.title()} Hand ({hand_shape} Element):\n"
        f"• Hand Element ({hand_shape}): {shape_desc}\n"
        f"• Heart Line (Hridaya Rekha): {heart_desc}\n"
        f"• Head Line (Mastishka Rekha): {head_desc}\n"
        f"• Life Line (Jeevan Rekha): {life_desc}\n"
        f"• Fate Line (Bhagya Rekha): {fate_desc}\n"
        f"• Prominent Mount ({dominant_mount}): {mount_desc}\n\n"
        "Disclaimer: Traditional palmistry is a cultural reflective art, not a medical diagnosis or deterministic life-span/career guarantee."
    )

    return {
        "hand_side": hand_side,
        "hand_shape": hand_shape,
        "image_metrics": image_metrics,
        "line_observations": {
            "heart_line": heart_line,
            "head_line": head_line,
            "life_line": life_line,
            "fate_line": fate_line,
            "dominant_mount": dominant_mount,
        },
        "interpretation": interpretation,
    }
