"""Slug generation utilities."""

import re
import unicodedata
from sqlalchemy.orm import Session
from models.pet import Pet


def normalize_name(name: str) -> str:
    """Normalize a pet name to a URL-friendly slug."""
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    name = name.lower().strip()
    name = re.sub(r"[^a-z0-9]+", "-", name)
    name = re.sub(r"-+", "-", name)
    name = name.strip("-")
    return name


def generate_unique_slug(name: str, db: Session) -> str:
    """Generate a unique slug from a pet name."""
    base = normalize_name(name)
    slug = base
    counter = 1

    while db.query(Pet).filter(Pet.slug == slug).first():
        slug = f"{base}-{counter}"
        counter += 1

    return slug
