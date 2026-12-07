# Atria One — update-ready foundation

This is the existing five-tool V5 app with a same-site knowledge update reader. It does not contain the remaining 95 planned tools. No AI API is required.

## Publish
Create a dedicated repository called `atria-one`. Upload these files at its root, preserving directories. In Settings > Pages, choose Deploy from a branch, main, / (root). GitHub Pages is suitable for the static app, not the optional Python backend. Check the Pages deployment and open the published URL. Local HTML continues to use the built-in knowledge.

## Daily knowledge updates
Use a pull request to update `data/knowledge.json`. Format: `{ "format": "atria-knowledge-update-v1", "updated": "YYYY-MM-DD", "entries": [{ "title": "Topic", "keywords": "search terms", "body": "Original simple-English explanation", "source": "https://authoritative-source.example/page", "verified": "YYYY-MM-DD" }] }`. Keep existing entries unless correcting or retiring them. Titles must be unique. Entries with the same title as built-in topics replace those topics for retrieval. Review sources for actual accuracy; format checks alone are not fact-checking. Do not include personal data, secrets or copyrighted passages. The initial update file is intentionally empty; existing built-in notes remain available and are not independently verified.

## Weekly tools review
Create a separate branch and pull request for genuine tool improvements; test behavior and compatibility before merging. Never delete users' saved data. App changes require editing actual code, not merely changing a catalog number. Protect main with required review/checks where supported. No automatic merging or publishing is configured by this package. Git history permits rollback after a bad update. The web app reads the latest published knowledge on opening and offers a manual refresh. No background work or live model is provided by Pages.

## Version 6
Install the website from a supported browser. Previously opened tools are cached; tools not yet opened need internet. Nine lightweight utilities join the original five. Knowledge is checked on open, reconnection, foreground return and periodically; validated data is cached separately. Code and tool files are updated via HTTPS; reload after saving work when a new release is shown. No native APK yet. 

Security: public client code is visible, not secret. Do not place keys or private user information in this repo. Only merge reviewed changes, enable GitHub 2FA, restrict main branch writes with repository rules where available, and keep private server code and credentials separate. CSP blocks external scripts and inline script execution; no third-party script dependencies. Data validation is not digital signature verification. Local storage is not encryption. Use a separate release cache name and update release.json for each release. 


## Pre-release 6.2 quality pass
This is a review build, not a released APK. Shared styling, recent/pinned tools, category filters, return navigation and optional local chat history were added. Personal backup export is available; automatic restore is not implemented. The structured assistant now supports extra geometry, density, interest, number-base and fraction calculations. It is not an unrestricted language model. The original modules and nine utility apps have targeted reliability and usability updates. CI runs JavaScript syntax checks, knowledge validation, three reasoning suites, and browser integration tests. Do not treat passing targeted tests as proof of general intelligence, complete security, or full Android compatibility. Before public release, review branch protection, all referenced knowledge sources, browser/device compatibility, data restore, and native packaging/signing if desired.
