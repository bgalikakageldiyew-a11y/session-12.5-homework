from __future__ import annotations

from typing import Dict, Any, Tuple, Optional


ALLOWED_STATUSES = {"reading", "finished", "want_to_read"}


def validate_book_form(form: Any) -> Tuple[bool, Dict[str, str], Dict[str, Any]]:
    errors: Dict[str, str] = {}
    cleaned: Dict[str, Any] = {}

    title = (form.get("title") or "").strip()
    author = (form.get("author") or "").strip()
    status = (form.get("status") or "").strip()
    rating_raw = (form.get("rating") or "").strip()
    review = (form.get("review") or "").strip()

    if not title:
        errors["title"] = "Title is required."
    elif len(title) > 200:
        errors["title"] = "Title must be under 200 characters."

    if not author:
        errors["author"] = "Author is required."
    elif len(author) > 120:
        errors["author"] = "Author must be under 120 characters."

    if status not in ALLOWED_STATUSES:
        errors["status"] = "Invalid status selected."

    rating: Optional[int] = None
    if rating_raw:
        try:
            rating_val = int(rating_raw)
            if rating_val < 1 or rating_val > 5:
                errors["rating"] = "Rating must be between 1 and 5."
            else:
                rating = rating_val
        except ValueError:
            errors["rating"] = "Rating must be a whole number."

    if len(review) > 1000:
        errors["review"] = "Review must be under 1000 characters."

    cleaned.update(
        {
            "title": title,
            "author": author,
            "status": status,
            "rating": rating,
            "review": review,
        }
    )

    return not errors, errors, cleaned


def parse_status_filter(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    if value in ALLOWED_STATUSES:
        return value
    return None

