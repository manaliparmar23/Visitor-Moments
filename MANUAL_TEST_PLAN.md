# Manual Test Plan and Results

Run the app locally before submission. Record the actual result and date in the final column; do not mark a test as passed until you have performed it.

| No. | Test | Steps | Expected result | Actual result |
|---|---|---|---|---|
| 1 | Home page | Open `/` | Upload form appears | Not run |
| 2 | Required name | Submit without a name | Validation message appears | Not run |
| 3 | Required consent | Submit without checking consent | Upload is rejected | Not run |
| 4 | Valid image | Upload one JPG/PNG/WEBP under 10 MB with consent | Success message; photo appears in slideshow | Not run |
| 5 | Invalid extension | Try a PDF or TXT file | Upload is rejected | Not run |
| 6 | Invalid image content | Rename a text file to `.jpg` and upload | Upload is rejected | Not run |
| 7 | File size | Upload an image larger than 10 MB | Upload is rejected | Not run |
| 8 | Maximum count | Select more than 10 photos | Upload is rejected | Not run |
| 9 | Returning visitor | Upload again using the same email | New photos are associated with the existing visitor | Not run |
| 10 | Slideshow timing | Open `/slideshow` with multiple photos | Image changes every 5 seconds | Not run |
| 11 | New photo while slideshow runs | Upload another photo in a second browser | New photo appears after slideshow refresh | Not run |
| 12 | Admin protection | Open `/admin` while logged out | Redirect to admin login | Not run |
| 13 | Remove photo | Log in as admin and remove an approved photo | Photo no longer appears in slideshow | Not run |
| 14 | Removal request | Submit removal request and approve as admin | Visitor's approved photos are removed | Not run |
| 15 | No photos | Start with an empty database | Welcome screen appears | Not run |

## Automated tests

Run:

```powershell
python -m pytest -v
```

The automated tests currently check that the home and slideshow pages load, the admin dashboard requires login, and upload without consent is rejected.
