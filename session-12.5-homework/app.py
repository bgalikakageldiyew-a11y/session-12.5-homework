from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
)

from data import load_books, save_books, get_next_id
from validation import (
    validate_book_form,
    parse_status_filter,
)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-secret-key-change-me"

    data_file = Path(__file__).parent / "books.json"

    @app.route("/", methods=["GET", "POST"])
    def index():
        if request.method == "POST":
            is_valid, errors, cleaned = validate_book_form(request.form)
            if not is_valid:
                for field, message in errors.items():
                    flash(f"{field}: {message}", "error")
                # Redisplay list with entered values preserved via request.form
                books = load_books(data_file)
                status_filter = parse_status_filter(request.args.get("status"))
                filtered_books = _filter_books(books, status_filter)
                return render_template(
                    "index.html",
                    books=filtered_books,
                    status_filter=status_filter,
                    form_data=request.form,
                )

            books = load_books(data_file)
            new_book = {
                "id": get_next_id(books),
                **cleaned,
            }
            books.append(new_book)
            save_books(data_file, books)
            flash("Book added successfully.", "success")
            return redirect(url_for("index"))

        books = load_books(data_file)
        status_filter = parse_status_filter(request.args.get("status"))
        filtered_books = _filter_books(books, status_filter)
        return render_template(
            "index.html",
            books=filtered_books,
            status_filter=status_filter,
            form_data=None,
        )

    @app.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
    def edit_book(book_id: int):
        books = load_books(data_file)
        book = _find_book(books, book_id)
        if not book:
            flash("Book not found.", "error")
            return redirect(url_for("index"))

        if request.method == "POST":
            is_valid, errors, cleaned = validate_book_form(request.form)
            if not is_valid:
                for field, message in errors.items():
                    flash(f"{field}: {message}", "error")
                return render_template(
                    "edit_book.html",
                    book=book,
                    form_data=request.form,
                )

            book.update(cleaned)
            save_books(data_file, books)
            flash("Book updated successfully.", "success")
            return redirect(url_for("index"))

        return render_template(
            "edit_book.html",
            book=book,
            form_data=None,
        )

    @app.route("/books/<int:book_id>/delete", methods=["POST"])
    def delete_book(book_id: int):
        books = load_books(data_file)
        book = _find_book(books, book_id)
        if not book:
            flash("Book not found.", "error")
            return redirect(url_for("index"))

        books = [b for b in books if b["id"] != book_id]
        save_books(data_file, books)
        flash("Book deleted.", "success")
        return redirect(url_for("index"))

    @app.route("/api/books/<int:book_id>", methods=["DELETE"])
    def api_delete_book(book_id: int):
        books = load_books(data_file)
        book = _find_book(books, book_id)
        if not book:
            return jsonify({"success": False, "error": "Book not found."}), 404

        books = [b for b in books if b["id"] != book_id]
        save_books(data_file, books)
        return jsonify({"success": True})

    @app.route("/stats")
    def stats():
        books = load_books(data_file)
        totals = _compute_stats(books)
        return render_template("stats.html", stats=totals)

    return app


def _filter_books(books: List[Dict[str, Any]], status_filter: Optional[str]):
    if not status_filter:
        return sorted(books, key=lambda b: b.get("title", "").lower())
    return sorted(
        [b for b in books if b.get("status") == status_filter],
        key=lambda b: b.get("title", "").lower(),
    )


def _find_book(books: List[Dict[str, Any]], book_id: int) -> Optional[Dict[str, Any]]:
    for book in books:
        if book.get("id") == book_id:
            return book
    return None


def _compute_stats(books: List[Dict[str, Any]]) -> Dict[str, Any]:
    total = len(books)
    by_status: Dict[str, int] = {"reading": 0, "finished": 0, "want_to_read": 0}
    total_rating = 0
    rated_count = 0

    for book in books:
        status = book.get("status")
        if status in by_status:
            by_status[status] += 1

        rating = book.get("rating")
        if isinstance(rating, (int, float)):
            total_rating += rating
            rated_count += 1

    avg_rating: Optional[float] = None
    if rated_count:
        avg_rating = round(total_rating / rated_count, 2)

    return {
        "total_books": total,
        "by_status": by_status,
        "average_rating": avg_rating,
    }


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)

