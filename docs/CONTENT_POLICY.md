# Content and attribution policy

The bot accounts republish pointers to other organisations' work. This page says what they do with that content and how a publisher can ask for changes.

## What a post contains

- The original title.
- A short summary, normally one to three sentences, written by a language model from the publisher's own text. When the model is unavailable, the bot uses an excerpt of the original instead.
- A link to the original item on the publisher's site. Every post has one.
- Hashtags, and sometimes the item's preview image.

Posts never reproduce a full article or report.

## Summaries are machine-written

Summaries are generated automatically and are not reviewed by a person before posting. They can be incomplete or wrong. The linked original is always the authoritative version; if a summary misrepresents it, please tell us so we can remove the post.

## Images

When a publisher sets a preview image for an item (its Open Graph image), the bot may attach that image to the post, as link previews do. Images stay the property of their owners.

## Archived report files

For ReliefWeb reports, the instance can be configured to keep a copy of each report's attachments (PDFs, maps, infographics) in private storage. The purpose is preservation: reports are sometimes withdrawn or moved, and responders refer back to them. The archive is not published or redistributed. This feature is off by default.

## How the bot behaves towards sources

- It identifies itself with a `HumanitarianObserverBot` User-Agent that links to the instance.
- It visits each source roughly once an hour and only reads public feeds and public APIs.
- It uses ReliefWeb and HDX through their public APIs, under their terms of use, with a registered application name.

## Sources

The current list is in [`bot/seed_sources.py`](../bot/seed_sources.py). Sources are chosen because they are public, relevant to humanitarian response, and publish a feed or API meant for reuse.

## Asking for a change

If you publish one of these sources and want it removed, attributed differently, or a specific post taken down, contact the instance's moderation team through [humanitarian.observer/about](https://humanitarian.observer/about) or open an issue in this repository. We will act on removal requests from publishers without asking for a reason.
