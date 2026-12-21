# content-routing Specification

## Purpose

Defines how every piece of migrated content is addressed on the site: which URL each kind of item lives at, and the rules that decide whether an item is published at all.

## Requirements

### Requirement: Journal articles are addressed by their issue

The system SHALL address a journal article at `/journal/issue/issue-NN/<slug>/`, where `NN` is the article's issue number padded to two digits and `<slug>` is the article's filename without its extension.

#### Scenario: An article card links to the article

- **WHEN** a journal article is rendered as a card
- **THEN** the card links to `/journal/issue/issue-NN/<slug>/`
- **AND** that URL resolves to the article's page

#### Scenario: The article count matches the issue

- **WHEN** an issue's page lists its articles
- **THEN** every article with that issue number appears
- **AND** every article in the collection with that issue number appears exactly once

### Requirement: Literature entries are published under the literature collection

The system SHALL publish an entry whose `section` is `literature` at `/literature/<slug>/`, and SHALL list it on `/literature/`.

#### Scenario: The literature index lists its entries

- **WHEN** the literature index is built
- **THEN** it lists every entry whose `section` is `literature`
- **AND** it does not list entries whose `section` is `journal-article`

#### Scenario: A literature entry has a detail page

- **WHEN** a literature entry is published
- **THEN** `/literature/<slug>/` resolves and renders its body
- **AND** the entry does not also appear under a journal issue route

### Requirement: Static pages are addressed by their own path

The system SHALL publish each page in the `pages` collection at the path its `legacyPath` names, unless a dedicated route already serves that content.

#### Scenario: A migrated page is published

- **WHEN** the site is built
- **THEN** every page in the `pages` collection either has a route resolving 200, or is folded into a route that carries its content forward

#### Scenario: A superseded page keeps its content

- **WHEN** a page's content is already carried by a dedicated route
- **THEN** that content is present on the dedicated route
- **AND** no duplicate route publishes it a second time

### Requirement: Content without an issue is not published

The system SHALL NOT publish a collection entry that has no issue number, and SHALL exclude it from every index, feed and search result.

#### Scenario: An entry with no issue number stays unreachable

- **WHEN** a journal collection entry has no issue number
- **THEN** no route publishes it
- **AND** it is absent from the journal index, the RSS feed and the search index

#### Scenario: Archived content remains in the repository

- **WHEN** an entry is kept for archival
- **THEN** its content remains in the repository and in version control
- **AND** it is not linked from any page

### Requirement: Every internal link resolves

The system SHALL provide a link for every piece of content it lists, and every such link SHALL resolve to a page on the site.

#### Scenario: A listing has no dead links

- **WHEN** the homepage, the journal index, the literature index, the conferences index and the podcasts index are built
- **THEN** every internal link on them resolves to a page
- **AND** no link targets a URL the site does not publish
