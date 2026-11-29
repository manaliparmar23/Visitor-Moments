# Assumptions and Decisions

This document records choices made where the assignment brief did not specify exact behaviour.

| Topic | Assumption / decision |
|---|---|
| Application name | Visitor Moments |
| Slideshow duration | Each photo is displayed for 5 seconds. |
| Upload quantity | A visitor can upload up to 10 photos in one submission. |
| File formats | JPG, JPEG, PNG and WEBP are accepted. |
| File size | Each photo must be 10 MB or smaller. |
| Returning visitor identification | Email address is used as the matching key. Reusing an email adds photos to the same visitor record. |
| Identity verification | Email matching is not proof that a person owns an email address. The first version does not use OTP or email verification. |
| Public display consent | The visitor must tick a consent checkbox before upload. The visitor confirms they have permission to share identifiable people in the photos. |
| Personal information on TV | Visitor email addresses and other contact details are never displayed. Only the visitor's chosen name is shown. |
| Upload validation | The app checks extension, file size and whether the file can be opened as an image. |
| Invalid uploads | A failed submission is rolled back and any files already saved during that submission are deleted. |
| Storage | Photo files are stored in the local `uploads/` directory. Metadata is stored in SQLite. |
| File naming | The server assigns random unique filenames to avoid collisions. |
| Slideshow order | Approved photos are shown in chronological upload order. |
| New uploads | The slideshow refreshes its list every 5 seconds. A new photo is included after the next refresh. |
| Simultaneous uploads | Each upload gets unique filenames; database records are committed together per submission. |
| Removed photos | Removed photos are excluded from the slideshow and the file is deleted from local storage. |
| Removal requests | A visitor can submit an email-based removal request. An administrator reviews and approves it. |
| Admin access | Admin routes require a login. Credentials are configured locally in `.env`. |
| No photos available | A welcome screen appears until an approved photo is available. |
| Theme | White background with soft pastel pink, blue and lavender accents. |
| Deployment | Local storage and SQLite are used for this coursework version. A public deployment needs persistent storage and production configuration. |

## Known limitations

- Email address is not verified in this version.
- There is no automatic image moderation; the administrator must review content.
- Local filesystem storage is not suitable for every cloud hosting platform.
- The sample admin login is intended for coursework/local demonstration. Set a strong password before any deployment.
