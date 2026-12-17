"""The event running now: its slug, ImageKit folders and landing URL.

Moved from server.py unchanged (S8).
"""

import logging
import re

from config.settings import BASE_DOMAIN, EVENT_SLUG, IK_BASE_FOLDER, IK_CLEAN_BASE_FOLDER

logger = logging.getLogger("glitchbooth.booth.event")


def _normalize_slug(slug) -> str:
    return (slug or "").strip().strip("/")


def current_event_slug() -> str:
    return _normalize_slug(EVENT_SLUG)


def get_ik_target_folder(slug=None) -> str:

    # Computes the ImageKit folder path dynamically at call-time. 'slug' is the event a
    # capture was taken in; None means the event running now.
    # - Naked Mode (""):      '/booth_captures'
    # - Event Mode ("slug"):  '/booth_captures/slug'

    slug = current_event_slug() if slug is None else _normalize_slug(slug)
    if slug:
        return f"/{IK_BASE_FOLDER}/{slug}"
    return f"/{IK_BASE_FOLDER}"


def get_ik_clean_folder(slug=None) -> str:

    # Same structure as get_ik_target_folder(), under the sibling clean base folder.
    # - Naked Mode (""):      '/booth_captures_clean'
    # - Event Mode ("slug"):  '/booth_captures_clean/slug'

    slug = current_event_slug() if slug is None else _normalize_slug(slug)
    if slug:
        return f"/{IK_CLEAN_BASE_FOLDER}/{slug}"
    return f"/{IK_CLEAN_BASE_FOLDER}"


def get_landing_url(ts: str, slug=None) -> str:

    # Constructs the landing URL for capture timestamp 'ts'.
    # - Naked Mode (""):      'https://glitchbooth.online/p/{ts}'
    # - Event Mode ("slug"):  'https://glitchbooth.online/slug/p/{ts}'

    slug = current_event_slug() if slug is None else _normalize_slug(slug)
    domain = BASE_DOMAIN.rstrip("/")
    if slug:
        return f"{domain}/{slug}/p/{ts}"
    return f"{domain}/p/{ts}"


if not re.fullmatch(r"[A-Za-z0-9._-]*", current_event_slug()):
    logger.warning(
        "[CONFIG] EVENT_SLUG=%r contains characters other than letters, digits, '.', '_' and '-'. It is used exactly as written; check that it matches the website's slug.",
        EVENT_SLUG,
    )
