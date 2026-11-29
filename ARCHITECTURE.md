# Architecture — Visitor Moments

## 1. Technology choices

- **Python + Flask:** simple web framework for handling pages, uploads and API requests.
- **Flask-SQLAlchemy + SQLite:** stores visitor details, photo metadata and removal requests.
- **Pillow:** checks that uploaded files contain valid image data.
- **HTML/CSS/JavaScript:** creates the visitor form, admin page and TV slideshow.
- **pytest:** automated checks for important routes and access control.

## 2. High-level architecture

```mermaid
flowchart TD
    V[Visitor browser] -->|Name, email, consent, photos| F[Flask application]
    F -->|Validate file and consent| U[Upload validation]
    U -->|Visitor and photo metadata| DB[(SQLite database)]
    U -->|Image file| FS[Local uploads folder]
    TV[TV / slideshow browser] -->|Request photo list| API[Flask photo API]
    API --> DB
    API -->|Approved photo URLs| TV
    TV -->|Load image| FS
    A[Administrator] -->|Login and moderation| F
    F --> DB
    F --> FS
```

## 3. Data model

```mermaid
erDiagram
    VISITOR ||--o{ PHOTO : uploads
    VISITOR ||--o{ REMOVAL_REQUEST : submits
    VISITOR {
        int visitor_id PK
        string name
        string email UK
        datetime created_at
    }
    PHOTO {
        int photo_id PK
        int visitor_id FK
        string filename UK
        string original_filename
        int file_size
        string mime_type
        boolean consent
        datetime consent_at
        string status
        datetime uploaded_at
    }
    REMOVAL_REQUEST {
        int request_id PK
        int visitor_id FK
        string email
        string status
        datetime created_at
    }
```

## 4. Main workflow

1. Visitor opens the home page and enters name and email.
2. Visitor selects up to ten photos and gives public-display consent.
3. Flask validates each file's extension, size and image content.
4. The visitor record is found by email or created if it is a new visitor.
5. Valid photo files are saved using unique server-generated filenames; metadata is committed to SQLite.
6. The slideshow page requests the list of approved photos and displays them in upload order.
7. The slideshow refreshes the list periodically to include new uploads.
8. An administrator can remove individual photos or approve a visitor's removal request.

## 5. Important routes

| Route | Purpose |
|---|---|
| `/` | Visitor upload page |
| `/upload` | Accept and validate photo uploads |
| `/slideshow` | TV slideshow page |
| `/api/photos` | Return approved photo list |
| `/uploads/<filename>` | Serve an approved photo |
| `/remove-request` | Submit a photo-removal request |
| `/admin/login` | Administrator login |
| `/admin` | Protected moderation dashboard |
| `/admin/photo/<id>/remove` | Remove one photo |
| `/admin/removal-request/<id>/approve` | Remove a visitor's approved photos |

## 6. Security and privacy notes

- Never display visitor email addresses in the slideshow.
- Require consent before accepting public-display photos.
- Validate actual image content, not just the extension.
- Use random filenames to reduce filename collisions and path manipulation risks.
- Keep `.env` out of Git.
- Use HTTPS, persistent storage, backups and a production WSGI server before public deployment.
