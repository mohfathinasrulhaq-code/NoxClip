import asyncio
import logging
import os
import re
import subprocess
import tempfile
from typing import Any, Dict, List, Optional

import httpx
import ffbin  # type: ignore
import llm  # type: ignore

logger = logging.getLogger("openclip.illustrator")

WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "OpenClip/1.0 (https://github.com/openclip; openclip@example.com)"


def extract_topic_queries(
    title: str,
    reason: str,
    tags: List[str],
    transcript_segments: List[Dict[str, Any]],
    clip_start: float,
    clip_end: float,
) -> List[str]:
    """Build clean search queries from clip metadata and transcript."""
    queries: List[str] = []

    if tags:
        clean_tags = [re.sub(r"[^a-zA-Z0-9\s]", "", t).strip() for t in tags if t]
        clean_tags = [t for t in clean_tags if len(t) >= 3]
        if clean_tags:
            queries.append(" ".join(clean_tags[:2]))

    if title:
        clean_title = re.sub(r"[^a-zA-Z0-9\s]", " ", title).strip()
        words = [w for w in clean_title.split() if len(w) > 3]
        if words:
            queries.append(" ".join(words[:3]))

    # Fallback: extract longest/most meaningful words from transcript in window
    if not queries and transcript_segments:
        clip_words: List[str] = []
        for seg in transcript_segments:
            if seg["end"] < clip_start or seg["start"] > clip_end:
                continue
            for w in re.sub(r"[^a-zA-Z0-9\s]", " ", seg.get("text", "")).split():
                if len(w) >= 5:
                    clip_words.append(w)
        if clip_words:
            queries.append(" ".join(clip_words[:3]))

    # Deduplicate while preserving order
    seen = set()
    unique: List[str] = []
    for q in queries:
        ql = q.lower()
        if ql and ql not in seen:
            seen.add(ql)
            unique.append(q)
    return unique


async def fetch_wikimedia_image(query: str, dest_path: str) -> Optional[str]:
    """Search Wikimedia Commons for a high-res open-source photo/illustration and download it."""
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": "6",  # File: namespace
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrlimit": "8",
        "prop": "imageinfo",
        "iiprop": "url|mime|size",
        "iiurlwidth": "1080",
    }
    headers = {"User-Agent": USER_AGENT}

    try:
        async with httpx.AsyncClient(timeout=15.0, headers=headers, follow_redirects=True) as client:
            resp = await client.get(WIKIMEDIA_API, params=params)
            if resp.status_code != 200:
                return None
            data = resp.json()
            pages = data.get("query", {}).get("pages", {})
            if not pages:
                return None

            best_url: Optional[str] = None
            for page in pages.values():
                info_list = page.get("imageinfo", [])
                if not info_list:
                    continue
                info = info_list[0]
                mime = info.get("mime", "")
                width = int(info.get("width", 0))
                height = int(info.get("height", 0))
                if mime not in ("image/jpeg", "image/png", "image/webp"):
                    continue
                if width < 600 or height < 400:
                    continue
                best_url = info.get("thumburl") or info.get("url")
                if best_url:
                    break

            if not best_url:
                return None

            img_resp = await client.get(best_url)
            if img_resp.status_code != 200 or len(img_resp.content) < 5000:
                return None

            with open(dest_path, "wb") as f:
                f.write(img_resp.content)
            return dest_path
    except Exception as exc:
        logger.warning("Wikimedia fetch failed for %r: %s", query, exc)
        return None


async def ai_suggest_illustration_queries(
    title: str,
    reason: str,
    tags: List[str],
    transcript_segments: List[Dict[str, Any]],
    clip_start: float,
    clip_end: float,
    provider: str,
    api_key: str,
    model: str,
) -> List[str]:
    """Use the configured AI model to pick the best visual search queries for the clip's topic."""
    if not provider or (not api_key and provider != "ollama"):
        return []

    snippet_parts: List[str] = []
    for seg in transcript_segments:
        if seg["end"] < clip_start or seg["start"] > clip_end:
            continue
        txt = seg.get("text", "").strip()
        if txt:
            snippet_parts.append(txt)
    transcript_snippet = " ".join(snippet_parts)[:800]

    prompt = (
        "You are a visual director for short-form vertical videos.\n"
        "Given the clip title, reason, tags, and transcript below, suggest 3 concise English "
        "search queries (2 to 4 words each) to find a real, high-resolution background photo or "
        "illustration on Wikimedia Commons that visually represents the main topic.\n"
        "Return ONLY a JSON array of 3 strings, e.g. [\"stock market chart\", \"city skyline night\", \"data center servers\"].\n\n"
        f"Title: {title}\n"
        f"Reason: {reason}\n"
        f"Tags: {', '.join(tags or [])}\n"
        f"Transcript: {transcript_snippet}\n"
    )
    try:
        raw = await llm._call_provider_with_retry(provider, api_key, model, prompt)
        match = re.search(r"\[.*?\]", raw, re.DOTALL)
        if match:
            import json
            parsed = json.loads(match.group(0))
            if isinstance(parsed, list):
                return [str(q).strip() for q in parsed if str(q).strip()][:3]
    except Exception as exc:
        logger.warning("AI illustration query suggestion failed, falling back to local keywords: %s", exc)
    return []


async def apply_illustrations(
    video_path: str,
    title: str,
    reason: str,
    tags: List[str],
    transcript_segments: List[Dict[str, Any]],
    clip_start: float,
    clip_end: float,
    provider: str = "",
    api_key: str = "",
    model: str = "",
) -> str:
    """
    Use the configured AI model (with local fallback) to pick an open-source
    full-frame illustration matching the clip's topic and composite it as a
    smooth full-screen B-roll cutaway (1080x1920) with fade in/out.
    """
    duration = max(0.0, clip_end - clip_start)
    if duration < 4.0:
        return video_path

    queries = await ai_suggest_illustration_queries(
        title, reason, tags, transcript_segments, clip_start, clip_end,
        provider, api_key, model,
    )
    if not queries:
        queries = extract_topic_queries(title, reason, tags, transcript_segments, clip_start, clip_end)
    if not queries:
        return video_path

    tmp_img = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False).name
    downloaded: Optional[str] = None
    try:
        for q in queries:
            downloaded = await fetch_wikimedia_image(q, tmp_img)
            if downloaded:
                break

        if not downloaded:
            return video_path

        # Place a 3.0s full-screen B-roll cutaway at 25% into the clip
        broll_start = round(max(1.0, duration * 0.25), 2)
        broll_dur = 3.0
        broll_end = round(min(duration - 0.5, broll_start + broll_dur), 2)
        if broll_end - broll_start < 1.5:
            return video_path

        output_path = video_path.replace(".mp4", "_broll.mp4")
        ffmpeg_path = ffbin.ffmpeg()

        # Scale & crop image to full 1080x1920 frame, fade in/out smoothly, overlay on main video
        filter_complex = (
            f"[1:v]scale=1080:1920:force_original_aspect_ratio=increase,"
            f"crop=1080:1920,format=yuva420p,"
            f"fade=t=in:st={broll_start}:d=0.35:alpha=1,"
            f"fade=t=out:st={broll_end - 0.35}:d=0.35:alpha=1[broll];"
            f"[0:v][broll]overlay=0:0:enable='between(t,{broll_start},{broll_end})'[outv]"
        )

        cmd = [
            ffmpeg_path,
            "-i", video_path,
            "-loop", "1", "-t", str(broll_end + 0.5), "-i", downloaded,
            "-filter_complex", filter_complex,
            "-map", "[outv]",
            "-map", "0:a?",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20",
            "-c:a", "copy",
            "-shortest",
            output_path, "-y",
        ]

        def _run() -> tuple[int, str]:
            res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
            return res.returncode, str(res.stderr)

        rc, stderr = await asyncio.to_thread(_run)
        if rc != 0:
            logger.warning("B-roll overlay failed: %s", stderr[-400:])
            if os.path.exists(output_path):
                os.remove(output_path)
            return video_path

        return output_path
    finally:
        if os.path.exists(tmp_img):
            try:
                os.remove(tmp_img)
            except OSError:
                pass
