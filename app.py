import os
import uuid
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path

from flask import (
    Flask, abort, flash, jsonify, redirect, render_template, request,
    send_from_directory, session, url_for
)
from PIL import Image, UnidentifiedImageError
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent
from extensions import db

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_PHOTOS_PER_UPLOAD = 10
SLIDE_DURATION_SECONDS = 5


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "development-only-change-me"),
        SQLALCHEMY_DATABASE_URI=os.getenv(
            "DATABASE_URL", "sqlite:///" + str(Path(app.instance_path) / "visitor_moments.db")
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=os.getenv("UPLOAD_FOLDER", str(ROOT / "uploads")),
        MAX_CONTENT_LENGTH=MAX_FILE_BYTES * MAX_PHOTOS_PER_UPLOAD + (1024 * 1024),
        ADMIN_USERNAME=os.getenv("ADMIN_USERNAME", "admin"),
        ADMIN_PASSWORD=os.getenv("ADMIN_PASSWORD", ""),
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    db.init_app(app)

    from models import Visitor, Photo, RemovalRequest

    with app.app_context():
        db.create_all()

    def admin_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("is_admin"):
                return redirect(url_for("admin_login", next=request.path))
            return view(*args, **kwargs)
        return wrapped

    @app.route("/")
    def home():
        return render_template("index.html", max_photos=MAX_PHOTOS_PER_UPLOAD)

    @app.route("/upload", methods=["POST"])
    def upload():
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        consent = request.form.get("consent") == "yes"
        files = request.files.getlist("photos")

        if not name or not email or "@" not in email:
            flash("Please enter your name and a valid email address.", "error")
            return redirect(url_for("home"))
        if not consent:
            flash("Please agree before displaying your photos on the slideshow.", "error")
            return redirect(url_for("home"))

        selected = [f for f in files if f and f.filename]
        if not selected:
            flash("Please choose at least one photo.", "error")
            return redirect(url_for("home"))
        if len(selected) > MAX_PHOTOS_PER_UPLOAD:
            flash(f"You can upload a maximum of {MAX_PHOTOS_PER_UPLOAD} photos at a time.", "error")
            return redirect(url_for("home"))

        visitor = Visitor.query.filter_by(email=email).first()
        if visitor is None:
            visitor = Visitor(name=name, email=email)
            db.session.add(visitor)
            db.session.flush()
        else:
            # Keep the latest supplied display name while retaining the visitor record.
            visitor.name = name

        saved_paths = []
        try:
            for file in selected:
                original_name = secure_filename(file.filename) or "photo"
                extension = original_name.rsplit(".", 1)[-1].lower() if "." in original_name else ""
                if extension not in ALLOWED_EXTENSIONS:
                    raise ValueError(f"{original_name}: only JPG, JPEG, PNG and WEBP files are allowed.")

                data = file.read(MAX_FILE_BYTES + 1)
                if len(data) > MAX_FILE_BYTES:
                    raise ValueError(f"{original_name}: each photo must be 10 MB or smaller.")
                if not data:
                    raise ValueError(f"{original_name}: the selected file is empty.")

                # Verify the actual image content rather than trusting the file extension.
                try:
                    from io import BytesIO
                    with Image.open(BytesIO(data)) as image:
                        image.verify()
                except (UnidentifiedImageError, OSError):
                    raise ValueError(f"{original_name}: this file is not a valid image.")

                stored_name = f"{uuid.uuid4().hex}.{extension}"
                destination = Path(app.config["UPLOAD_FOLDER"]) / stored_name
                destination.write_bytes(data)
                saved_paths.append(destination)

                photo = Photo(
                    visitor_id=visitor.visitor_id,
                    filename=stored_name,
                    original_filename=original_name,
                    file_size=len(data),
                    mime_type=file.mimetype or "application/octet-stream",
                    consent=True,
                    consent_at=datetime.now(timezone.utc),
                    status="approved",
                )
                db.session.add(photo)

            db.session.commit()
        except ValueError as exc:
            db.session.rollback()
            for path in saved_paths:
                path.unlink(missing_ok=True)
            flash(str(exc), "error")
            return redirect(url_for("home"))
        except Exception:
            db.session.rollback()
            for path in saved_paths:
                path.unlink(missing_ok=True)
            app.logger.exception("Photo upload failed")
            flash("The upload could not be completed. Please try again.", "error")
            return redirect(url_for("home"))

        flash("Your photos were uploaded and added to the slideshow!", "success")
        return redirect(url_for("home"))

    @app.route("/slideshow")
    def slideshow():
        return render_template("slideshow.html", duration=SLIDE_DURATION_SECONDS)

    @app.route("/api/photos")
    def api_photos():
        photos = (
            Photo.query.filter_by(status="approved")
            .order_by(Photo.uploaded_at.asc(), Photo.photo_id.asc())
            .all()
        )
        return jsonify([
            {
                "id": photo.photo_id,
                "url": url_for("uploaded_file", filename=photo.filename),
                "visitor": photo.visitor.name,
                "uploaded_at": photo.uploaded_at.isoformat() if photo.uploaded_at else None,
            }
            for photo in photos
        ])

    @app.route("/uploads/<path:filename>")
    def uploaded_file(filename):
        # Only serve filenames that exist in the database and are still approved.
        photo = Photo.query.filter_by(filename=filename, status="approved").first()
        if photo is None:
            abort(404)
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    @app.route("/remove-request", methods=["POST"])
    def remove_request():
        email = request.form.get("email", "").strip().lower()
        if not email or "@" not in email:
            flash("Enter the email address used for the upload.", "error")
            return redirect(url_for("home"))
        visitor = Visitor.query.filter_by(email=email).first()
        if visitor:
            db.session.add(RemovalRequest(visitor_id=visitor.visitor_id, email=email))
            db.session.commit()
        # Avoid revealing whether an email address exists in the system.
        flash("If photos are associated with that email, an administrator will review the removal request.", "success")
        return redirect(url_for("home"))

    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if request.method == "POST":
            username = request.form.get("username", "")
            password = request.form.get("password", "")
            configured_password = app.config.get("ADMIN_PASSWORD", "")
            if not configured_password:
                flash("Set ADMIN_PASSWORD in your .env file before using the admin area.", "error")
            elif username == app.config["ADMIN_USERNAME"] and (
                password == configured_password or check_password_hash(configured_password, password)
            ):
                session["is_admin"] = True
                return redirect(url_for("admin_dashboard"))
            else:
                flash("Incorrect username or password.", "error")
        return render_template("admin_login.html")

    @app.route("/admin/logout")
    def admin_logout():
        session.clear()
        return redirect(url_for("home"))

    @app.route("/admin")
    @admin_required
    def admin_dashboard():
        photos = Photo.query.order_by(Photo.uploaded_at.desc()).all()
        requests_pending = RemovalRequest.query.filter_by(status="pending").order_by(RemovalRequest.created_at.desc()).all()
        return render_template("admin.html", photos=photos, removal_requests=requests_pending)

    @app.route("/admin/photo/<int:photo_id>/remove", methods=["POST"])
    @admin_required
    def remove_photo(photo_id):
        photo = Photo.query.get_or_404(photo_id)
        photo.status = "removed"
        db.session.commit()
        (Path(app.config["UPLOAD_FOLDER"]) / photo.filename).unlink(missing_ok=True)
        flash("Photo removed from the slideshow.", "success")
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/removal-request/<int:request_id>/approve", methods=["POST"])
    @admin_required
    def approve_removal(request_id):
        removal = RemovalRequest.query.get_or_404(request_id)
        visitor = Visitor.query.get(removal.visitor_id)
        if visitor:
            photos = Photo.query.filter_by(visitor_id=visitor.visitor_id, status="approved").all()
            for photo in photos:
                photo.status = "removed"
                (Path(app.config["UPLOAD_FOLDER"]) / photo.filename).unlink(missing_ok=True)
        removal.status = "completed"
        db.session.commit()
        flash("The visitor's approved photos have been removed.", "success")
        return redirect(url_for("admin_dashboard"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "False").lower() == "true")
