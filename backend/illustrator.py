"""
illustrator.py — Open-source illustration overlay engine for OpenClip.

Fetches & caches open-source Twemoji (CC-BY 4.0) PNG illustrations matched to
Indonesian & English narration keywords, and composites them onto 9:16 clips
via FFmpeg overlay filters to boost visual clarity and audience retention.
"""

import asyncio
import logging
import os
import subprocess
from typing import Any, Dict, List, Optional, Tuple

import httpx  # type: ignore
from PIL import Image, ImageDraw  # type: ignore

import ffbin  # type: ignore

logger = logging.getLogger(__name__)

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "tmp", "assets", "illustrations")
TWEMOJI_CDN = "https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72"

# Keyword -> (twemoji_codepoint, fallback_color_rgb)
KEYWORD_ILLUSTRATIONS: Dict[str, Tuple[str, Tuple[int, int, int]]] = {
    # Money / Business / Profit
    "uang": ("1f4b0", (234, 179, 8)),
    "money": ("1f4b0", (234, 179, 8)),
    "cuan": ("1f4b8", (34, 197, 94)),
    "profit": ("1f4c8", (34, 197, 94)),
    "bisnis": ("1f4bc", (249, 115, 22)),
    "business": ("1f4bc", (249, 115, 22)),
    # Growth / Viral / Fire
    "viral": ("1f525", (239, 68, 68)),
    "naik": ("1f680", (249, 115, 22)),
    "growth": ("1f680", (249, 115, 22)),
    "sukses": ("1f3c6", (234, 179, 8)),
    "success": ("1f3c6", (234, 179, 8)),
    # Ideas / AI / Tech
    "ide": ("1f4a1", (250, 204, 21)),
    "idea": ("1f4a1", (250, 204, 21)),
    "ai": ("1f916", (249, 115, 22)),
    "otak": ("1f9e0", (239, 68, 68)),
    "brain": ("1f9e0", (239, 68, 68)),
    "kode": ("1f4bb", (59, 130, 246)),
    "code": ("1f4bb", (59, 130, 246)),
    # Warning / Mistake / Important
    "bahaya": ("26a0", (239, 68, 68)),
    "warning": ("26a0", (239, 68, 68)),
    "salah": ("274c", (239, 68, 68)),
    "mistake": ("274c", (239, 68, 68)),
    "penting": ("2757", (249, 115, 22)),
    "important": ("2757", (249, 115, 22)),
    # Time / Speed
    "waktu": ("23f1", (249, 115, 22)),
    "time": ("23f1", (249, 115, 22)),
    "cepat": ("26a1", (250, 204, 21)),
    "fast": ("26a1", (250, 204, 21)),
}


def _create_fallback_badge(path: str, color: Tuple[int, int, int]) -> str:
    """Create a clean circular badge PNG if offline."""
    img = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((8, 8, 112, 112), fill=(*color, 220), outline=(255, 255, 255, 230), width=4)
    img.save(path, "PNG")
    return path


async def _get_illustration_asset(codepoint: str, fallback_color: Tuple[int, int, int]) -> str:
    """Fetch open-source Twemoji PNG and cache locally."""
    os.makedirs(ASSETS_DIR, exist_ok=True)
    local_path = os.path.join(ASSETS_DIR, f"{codepoint}.png")
    if os.path.exists(local_path):
        return local_path

    url = f"{TWEMOJI_CDN}/{codepoint}.png"
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                with open(local_path, "wb") as f:
                    f.write(resp.content)
                return local_path
    except Exception as exc:
        logger.debug(f"Could not fetch open-source illustration {url}: {exc}")

    return _create_fallback_badge(local_path, fallback_color)


def _find_illustration_cues(
    clip_segments: List[Dict[str, Any]],
    clip_start: float,
    max_cues: int = 4,
) -> List[Dict[str, Any]]:
    """Scan clip transcript segments for narration keywords and return timed cues."""
    cues: List[Dict[str, Any]] = []
    last_end = -5.0

    for seg in clip_segments:
        text_lower = str(seg.get("text", "")).lower()
        rel_start = max(0.0, float(seg.get("start", 0.0)) - clip_start)
        if rel_start - last_end < 6.0:
            continue

        for kw, (codepoint, color) in KEYWORD_ILLUSTRATIONS.items():
            if kw in text_lower.split():
                rel_end = rel_start + 2.5
                cues.append({
                    "codepoint": codepoint,
                    "color": color,
                    "start": rel_start,
                    "end": rel_end,
                })
                last_end = rel_end
                break

        if len(cues) >= max_cues:
            break

    return cues


async def add_illustration_overlays(
    video_path: str,
    clip_segments: List[Dict[str, Any]],
    clip_start: float,
) -> str:
    """
    Overlay timed open-source illustrations onto the top-center of a 9:16 clip.
    Returns the new video path, or the original path if no cues match.
    """
    cues = _find_illustration_cues(clip_segments, clip_start)
    if not cues:
        return video_path

    asset_paths: List[str] = []
    for cue in cues:
        path = await _get_illustration_asset(cue["codepoint"], cue["color"])
        asset_paths.append(path)

    ffmpeg_path = ffbin.ffmpeg()
    cmd: List[str] = [ffmpeg_path, "-i", video_path]
    for path in asset_paths:
        cmd.extend(["-i", path])

    filter_parts: List[str] = []
    prev_label = "[0:v]"
    for idx, cue in enumerate(cues):
        in_idx = idx + 1
        scaled_label = f"[ill{idx}]"
        out_label = f"[v{idx}]" if idx < len(cues) - 1 else "[vout]"
        filter_parts.append(f"[{in_idx}:v]scale=130:130{scaled_label}")
        filter_parts.append(
            f"{prev_label}{scaled_label}overlay=(W-w)/2:220:"
            f"enable='between(t,{cue['start']:.2f},{cue['end']:.2f})'{out_label}"
        )
        prev_label = out_label

    output_path = video_path.replace(".mp4", "_illustrated.mp4")
    cmd.extend([
        "-filter_complex", ";".join(filter_parts),
        "-map", "[vout]",
        "-map", "0:a?",
        "-c:a", "copy",
        output_path, "-y",
    ])

    def _run() -> Tuple[int, str]:
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        return res.returncode, str(res.stderr)

    rc, err = await asyncio.to_thread(_run)
    if rc != 0:
        logger.warning(f"Illustration overlay skipped due to FFmpeg error: {err[:200]}")
        return video_path

    return output_path
