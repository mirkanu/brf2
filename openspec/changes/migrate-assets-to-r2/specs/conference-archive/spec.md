# Spec Delta

## Purpose

Defines the shape of a conference page — its metadata, its recordings and its programme — and the single podcast feed that carries the audio with one season per conference year.

## ADDED Requirements

### Requirement: Every conference page carries its own audio

The system SHALL present each conference's recordings on that conference's own page, and SHALL NOT publish a standalone page per speech.

#### Scenario: A conference page lists its speeches

- **WHEN** a conference has recordings
- **THEN** its page lists each speech with its title, speaker and audio player
- **AND** the player streams from the project's R2 bucket

#### Scenario: Speech audio is not duplicated

- **WHEN** a conference's audio is published
- **THEN** the audio appears on the conference's page
- **AND** no separate page exists for the same speech

### Requirement: One feed carries the conference audio, with a season per year

The system SHALL publish a single podcast feed containing every conference recording, with the season of each item set to the year of its conference, and the episode number set to the speech's position within that year.

#### Scenario: The feed covers every conference with audio

- **WHEN** the feed is generated
- **THEN** it contains every recording from every conference that has audio
- **AND** each item's season is the year of its conference

#### Scenario: The seasons are the conference years

- **WHEN** the feed's items are grouped by season
- **THEN** each group corresponds to one conference year
- **AND** a conference year does not appear in two seasons

#### Scenario: Episode numbers follow the source order

- **WHEN** the items within one season are ordered
- **THEN** they follow the order the speeches are given at the conference
- **AND** the episode numbers ascend from 1

### Requirement: The archive holds every conference year

The system SHALL publish a page for every conference year the old site holds, including the years that were never migrated.

#### Scenario: 2012 and 2014 are published

- **WHEN** the site is built
- **THEN** `/conferences/2012/` and `/conferences/2014/` resolve and render the full template
- **AND** each shows its speakers, venue, dates, programme PDF and recordings

#### Scenario: The conferences index lists every conference

- **WHEN** the conferences index is built
- **THEN** it lists every conference in the collection, in date order
- **AND** the year navigation links through them in sequence

### Requirement: A conference page carries its metadata

The system SHALL publish each conference's topic, speakers, venue, dates and programme PDF on its page, and SHALL render a field that has no value as absent rather than as a placeholder.

#### Scenario: A conference's details are shown

- **WHEN** a conference page is rendered
- **THEN** it shows the topic, the speakers, the venue, the dates and a link to the programme PDF
- **AND** the speaker names link to their author pages

#### Scenario: A conference with no programme PDF

- **WHEN** a conference has no programme PDF
- **THEN** the page does not render a programme link
- **AND** the page does not render an empty programme section
