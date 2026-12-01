# Admin Collective — Decision-making & Meeting Rules

> **Status:** DRAFT for debate · **Type:** Interim governance · **Version:** 0.1
> Companion to the [Admin Charter](governance-admin-charter.md), [Roles & Responsibilities](governance-roles-responsibilities.md), and [Code of Conduct & Conflict Policy](governance-code-of-conduct.md).

---

## 1. Default decision rule

The Collective decides by **majority vote of admins**, subject to the **quorum** (§3) and the **decision tiers** (§4) below. Higher-stakes decisions need higher thresholds.

We aim to reach agreement through discussion first and only call a formal vote when discussion has run its course. A vote is not a failure — it is how we move forward without one person blocking the group, and without endless deliberation.

> **OPEN QUESTION FOR THE GROUP:** Do we want a "consent check" before voting — i.e. ask "does anyone have a serious objection?" and only vote if someone does? This keeps majority voting but surfaces strong dissent before it's outvoted. Default in this draft: **yes, a consent check precedes every formal vote.**

## 2. Who votes

- **Admins** vote (one admin, one vote).
- **Moderators / Technical Stewards** who are not admins advise but do not vote _(per [Roles & Responsibilities](governance-roles-responsibilities.md) §1 — confirm)_.
- An admin with a **conflict of interest** on a matter must declare it and **recuse** from that vote (see [Code of Conduct](governance-code-of-conduct.md)). A recused admin does not count toward quorum **for that item**.

## 3. Quorum

- A decision is valid only if **at least [50% + 1, and never fewer than 3]** admins participate (present or voting async). _[Confirm the number.]_
- If quorum is not met, the decision is deferred to the next meeting or extended async window, after which the participating admins may decide if at least **[3]** take part.

## 4. Decision tiers and thresholds

Not every decision deserves the same weight. Three tiers:

| Tier | Examples | Threshold | Notice before vote |
|------|----------|-----------|--------------------|
| **Routine / operational** | Approving a user application, a single moderation action, a minor config change, agenda items | **Simple majority** of those voting | None — can be decided in-meeting or async |
| **Significant / policy** | Federation block or defederation, changing instance rules or moderation policy, admitting/renewing an admin, budget commitments, a phase rollout | **Majority of all admins** (not just those present) | **[3 days]** |
| **Constitutional / structural** | Amending any of the four governance documents, removing an admin, forming a legal entity, dissolving the platform | **Two-thirds (supermajority) of all admins** | **[7 days]** |

> **OPEN QUESTIONS FOR THE GROUP:**
> - Are these the right tiers and thresholds? In particular, is **two-thirds** right for removing an admin, or should that be higher?
> - **Defederation** is the most contentious recurring decision on the fediverse. Should it stay at "significant," or move up a tier? Should *emergency* defederation be allowed by fewer people, ratified later (see §6)?

## 5. Meetings

- **Cadence:** **[monthly]**, at a fixed recurring time chosen to work across the admins' time zones. _[Confirm.]_
- **Agenda:** circulated **[3 days]** ahead; any admin or community member may add items. No agenda item with policy/constitutional impact is voted on without the required notice (§4).
- **Facilitation & notes:** rotate the **facilitator** and **note-taker** roles each meeting so no one person controls the agenda or the record.
- **Notes** capture: who attended, decisions made, vote counts, recusals, and action items with owners. Published per the Charter's transparency rules.
- **Attendance:** an admin who misses **[3 consecutive]** meetings without input is checked in with; persistent disengagement is grounds for review of their seat.

## 6. Decisions between meetings (async)

Most decisions should not wait a month. Between meetings:

- Any admin may post a **proposal** to the admin channel / decision tool, tagged with its tier.
- The proposal stays open for the tier's **notice period** (§4) to allow objections and votes.
- It passes if it meets quorum and the tier threshold within the window.
- **Emergency exception:** for genuine emergencies (server compromise, active harassment campaign, illegal content, legal/safety threat), any **[two]** admins — at least one with the relevant access — may act immediately to protect the platform, then **report to the full Collective within [24 hours]** for ratification or reversal. _[Confirm who can invoke this and the time limit.]_

## 7. Recording decisions

- Every decision above "routine" is entered in the **decision log** at _[location — e.g. `governance-decisions.md`, a wiki, or a Loomio/forum thread]_.
- Each entry records: date, tier, summary, the proposal text, vote count, recusals, and a one-line rationale.
- The log is the single source of truth. "If it isn't in the log, it wasn't decided."

> **OPEN QUESTION FOR THE GROUP:** Which tool do we use for async proposals and the decision log? Options to weigh: a Markdown file in this repo (simple, git-tracked), a self-hosted forum/Discourse, or Loomio (purpose-built for group decisions, used by social.coop). Recommend starting with the repo file and upgrading only if needed.

## 8. Reconsidering decisions

- A decision can be revisited if **[two]** admins request it, or if new information materially changes the picture.
- A decision stands until formally reversed at the **same or higher tier** that made it.

---

## Changelog

| Version | Date | Change | Decided by |
|---------|------|--------|-----------|
| 0.1 | _[date]_ | Initial draft circulated for debate | _[author]_ |
