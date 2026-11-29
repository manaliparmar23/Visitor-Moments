# AI Usage Log

> Coursework note: This is a starter example of how to document AI assistance. Edit these entries to accurately reflect the prompts you personally used, the actual AI responses, and the corrections you made while building and testing the project. Do not claim an AI error was observed unless you actually observed it.

## Key prompts / interactions

1. **Planning:** "Help me break down a visitor photo slideshow assignment into pages, database tables and development stages."
   - Used for: planning the visitor upload page, slideshow and admin moderation workflow.

2. **Assumptions:** "List the missing requirements I should document for returning visitors, consent, file validation and concurrent uploads."
   - Used for: `ASSUMPTIONS.md`.

3. **Database design:** "Suggest a simple relational database design for visitors, uploaded photos and photo-removal requests."
   - Used for: `models.py`.

4. **Flask setup:** "Show me how to create a beginner-friendly Flask project with a virtual environment and requirements file."
   - Used for: setup instructions and project structure.

5. **Upload validation:** "How can Flask validate image extensions, file size and actual image content?"
   - Used for: upload checks with Pillow.

6. **Slideshow:** "Create a JavaScript slideshow that advances every five seconds and refreshes the approved photo list while running."
   - Used for: `static/js/slideshow.js`.

7. **Privacy:** "How should an app handle consent and visitor photo-removal requests?"
   - Used for: consent checkbox, removal-request route and admin review.

8. **Testing:** "Suggest pytest tests for the upload page, slideshow page and protected admin route."
   - Used for: `tests/test_app.py`.

## AI mistakes / limitations to check and document

The following are examples of issues to test for. Replace them with the actual AI mistakes you encounter and explain how you detected and corrected them.

### Example case 1 — File extension is not enough

- **Potential AI mistake:** A first draft might accept a file only because its name ends in `.jpg`.
- **How to detect:** Rename a text file to `fake.jpg` and try to upload it.
- **Correction:** Check the image content with Pillow's `Image.open(...).verify()` in addition to checking the extension.

### Example case 2 — Returning visitor is not verified identity

- **Potential AI mistake:** Treating a matching email address as proof that the uploader owns that email.
- **How to detect:** Review the workflow and notice that no verification email or OTP is sent.
- **Correction:** Document this limitation clearly. For a real public deployment, add email verification or another suitable identity check.

## Reflection

AI can speed up planning and provide code examples, but generated code must be reviewed and tested. I should verify each feature in my own environment, correct errors, and keep this log truthful to my actual development process.
