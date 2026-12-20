# Spec Delta

## Purpose

Defines where the site's PDF and audio files live, and the rule that nothing is served from a third-party host.

## ADDED Requirements

### Requirement: Every served file is hosted by this project

The system SHALL serve every PDF and every audio file from the project's own R2 bucket, and SHALL NOT reference a file hosted by Squarespace or Google Drive.

#### Scenario: No content links to Squarespace

- **WHEN** the site is built
- **THEN** no file under `src/content/` links to `static.squarespace.com`, `file.squarespace-cdn.com` or `images.squarespace-cdn.com`
- **AND** every referenced R2 object resolves 200

#### Scenario: An article's PDF is on this project's bucket

- **WHEN** an article has a PDF
- **THEN** its `pdfLink` names an object in the project's R2 bucket
- **AND** the article page offers it as a "Read PDF" link

#### Scenario: A missing PDF does not become a broken link

- **WHEN** an article has no PDF located for it
- **THEN** its page says the PDF is unavailable
- **AND** it does not link to a URL that resolves to an error

### Requirement: Asset objects are named consistently

The system SHALL store each article's PDF and each conference recording under a predictable object key in the R2 bucket, so that an object's presence can be checked by name without a listing.

#### Scenario: An article PDF's key follows the article's slug

- **WHEN** an article's PDF is uploaded
- **THEN** its object key is `pdfs/articles/<slug>.pdf`
- **AND** the article's `pdfLink` names that key

#### Scenario: A conference recording's key follows the conference and its order

- **WHEN** a conference recording is uploaded
- **THEN** its object key is `audio/conferences/<year>/<nn>-<title-slug>.mp3`
- **AND** the number orders it within the conference
