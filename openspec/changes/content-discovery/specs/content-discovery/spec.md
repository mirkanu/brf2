# Spec Delta

## Purpose

Defines how a visitor finds content on the site: by topic, by author, by text, and through the site's own navigation and outbound links.

## ADDED Requirements

### Requirement: Every tag on a published article has a topic page

The system SHALL publish a topic page for every tag carried by a published article, listing the articles that carry it.

#### Scenario: A topic page lists its articles

- **WHEN** a topic page is built
- **THEN** it lists every published article carrying that tag
- **AND** each article links to its own page

#### Scenario: A tag with no articles has no page

- **WHEN** a tag is carried by no published article
- **THEN** the site publishes no page for it

#### Scenario: A topic is reachable from its articles

- **WHEN** an article is displayed
- **THEN** the article's topics are visible
- **AND** each links to its topic page

### Requirement: Articles are addressable by their author

The system SHALL publish an author page for every author of a published article, listing that author's articles and any conference appearances.

#### Scenario: An author page lists its articles

- **WHEN** an author page is built
- **THEN** it lists every published article by that author
- **AND** each links to its own page

#### Scenario: An author page lists conference appearances

- **WHEN** an author has spoken at a conference
- **THEN** their author page lists the conference and the speech
- **AND** the conference link resolves to the conference's page

### Requirement: Every article is searchable by its text

The system SHALL provide a search that covers the full text of every article, whether that text is held inline or inside the article's PDF.

#### Scenario: A word in a PDF-only article is found

- **WHEN** a visitor searches for a word that appears in an article which has no inline text
- **THEN** the search returns that article
- **AND** the result links to the article's page

#### Scenario: A word in an article with inline text is found

- **WHEN** a visitor searches for a word that appears in an article with inline text
- **THEN** the search returns that article

#### Scenario: The index covers the whole corpus

- **WHEN** the site is built
- **THEN** the search index contains an entry for every published article
- **AND** the index is produced by the build, with no separate manual step

### Requirement: The site links out to the platforms where its audio is consumed

The system SHALL link to the BRF's Spotify show, its Apple Podcasts listing, its YouTube channel and its bookshop, from the footer and from the homepage.

#### Scenario: The footer carries the outbound links

- **WHEN** any page is rendered
- **THEN** the footer links to Spotify, Apple Podcasts, the YouTube channel and the bookshop
- **AND** each link resolves

#### Scenario: The homepage links to the podcast platforms

- **WHEN** the homepage is rendered
- **THEN** it links to the Spotify show and the Apple Podcasts listing
- **AND** each link resolves
