# Visitor Moments

A Flask web application where visitors upload photos and the photos appear in a continuously rotating slideshow on a TV or computer. Returning visitors can use the same email address to add more photos.

## Features

- Visitor name and email registration.
- Returning-visitor matching by email address.
- Multiple photo upload (up to 10 photos per submission).
- JPG, JPEG, PNG and WEBP validation; maximum 10 MB per image.
- Explicit consent before public slideshow display.
- Five-second slideshow display duration.
- Slideshow refreshes its photo list while running.
- Private administrator login and photo removal.
- Visitor photo-removal request form.
- SQLite metadata database and local image storage.

## Technology

Python, Flask, Flask-SQLAlchemy, SQLite, Pillow, HTML, CSS and JavaScript.

## Requirements

- Python 3.10 or newer
- Visual Studio Code (recommended)
- Internet browser

## Setup on Windows

1. Extract the ZIP file.
2. Open the `Visitor-Moments` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this in the same terminal and activate again:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\venv\Scripts\Activate.ps1
   ```

5. Install packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

6. Create your private environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

7. Open `.env` and change `SECRET_KEY` and `ADMIN_PASSWORD` to your own private values. Do not upload `.env` to GitHub.

8. Start the website:

   ```powershell
   python app.py
   ```

9. Open `http://127.0.0.1:5000` in Chrome or another browser.

## How to use

- **Visitor upload:** Open the home page, enter a name and email, select up to 10 photos, tick the consent checkbox and upload.
- **TV slideshow:** Open `http://127.0.0.1:5000/slideshow` on the TV/computer browser. Keep this page open. Each photo is shown for five seconds.
- **Admin:** Open `/admin/login`. Use the username and password configured in `.env`. Review uploaded photos and removal requests.

## Run tests

With the virtual environment activated:

```powershell
python -m pytest -v
```

## Project files

- `app.py` — Flask routes, upload validation, slideshow API and admin actions.
- `models.py` — database tables.
- `extensions.py` — shared SQLAlchemy database extension.
- `templates/` — HTML pages.
- `static/` — CSS and JavaScript.
- `uploads/` — uploaded image files (not committed to Git).
- `tests/` — automated tests.
- `ASSUMPTIONS.md` — decisions made where the assignment did not specify details.
- `ARCHITECTURE.md` — architecture and data model.
- `AI_LOG.md` — example AI interactions and corrections.

## Important deployment notes

This starter project stores photos on the local filesystem and uses SQLite. For a public deployment, choose a host with persistent storage or move photos to object storage, use a production database, set strong secrets, enable HTTPS, configure backups, and run behind a production WSGI server. The Flask development server is for local testing only.

## Privacy and safety

Visitors must actively consent before upload. Email addresses are used to associate returning uploads and are never shown on the slideshow. An email address is not proof of identity. An administrator should review removal requests and inappropriate content. Do not upload private or sensitive images.
