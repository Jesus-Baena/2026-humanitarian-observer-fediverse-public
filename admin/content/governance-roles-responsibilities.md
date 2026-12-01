# Admin Collective — Roles & Responsibilities

> **Status:** DRAFT for debate · **Type:** Interim governance · **Version:** 0.1
> Companion to the [Admin Charter](governance-admin-charter.md), [Decision-making & Meeting Rules](governance-decision-making.md), and [Code of Conduct & Conflict Policy](governance-code-of-conduct.md).

---

## 1. Roles at a glance

The platform separates **technical/server power** from **community/moderation power** so that no single person holds everything. During the interim period we use three roles. One person may hold more than one role, but we aim to spread them.

| Role | Holds | Core job |
|------|-------|----------|
| **Admin** | Full Mastodon admin rights + voting seat in the Collective | Steward the platform: policy, federation, membership, technical direction |
| **Moderator** | Mastodon moderation rights (no server/infrastructure access) | Day-to-day moderation: reviewing reports, applying actions per [governance.md](governance.md) |
| **Technical Steward** | Server / infrastructure / DNS / backups access | Keep the platform running and secure; execute technical decisions of the Collective |

> **OPEN QUESTION FOR THE GROUP:** Are Moderators members of the Collective with a vote, or do they advise without voting? Default in this draft: **Admins vote; Moderators and Stewards advise unless they are also Admins.** Confirm or change.

## 2. Admin — responsibilities

Each Admin commits to:

- Attend the regular meeting (or send input async if absent) — see [Decision-making & Meeting Rules](governance-decision-making.md).
- Participate in decisions and votes in good faith.
- Take a share of operational work (a moderation shift, an on-call week, a working task) — admins are working stewards, not a board that only votes.
- Uphold humanitarian principles and the [Admin Code of Conduct](governance-code-of-conduct.md), including OPSEC and conflict-of-interest rules.
- Protect credentials and follow security practices (2FA mandatory, no credential sharing).

### Expected time commitment

Approximately **[2–4 hours/month]** for meetings plus a rotating operational share. _[Set a realistic figure; under-promising here causes burnout and silent dropout, the most common failure mode for volunteer collectives.]_

## 3. Recruitment criteria — who can be an admin

Candidates should meet **all** of the following:

- **Sector grounding:** active in or adjacent to the humanitarian sector, consistent with the platform's purpose.
- **Standing in the community:** an existing, verified member of `humanitarian.observer` in good standing _[or willing to become one before confirmation]_.
- **Trust & judgment:** demonstrated good judgment on sensitive content; understands OPSEC and "do no harm."
- **Reliability:** realistically able to meet the time commitment in §2.
- **No disqualifying conflict of interest:** see [Code of Conduct](governance-code-of-conduct.md). Donor and vendor representatives are welcome but must declare interests and may be capped (see below).

### Composition safeguards

- To protect neutrality, **no single organization or interest group should hold a majority of admin seats.** Suggested cap: **no more than [one-third] of admins from any one organization or category (donor / vendor / single agency).** _[Confirm the cap.]_
- Aim for diversity of geography, gender, and organizational type, weighted toward **practitioners and local/national actors**, not only HQ or donor staff.

## 4. Selection process (interim)

For the **founding cohort** (bootstrapping — there is no Collective yet to vote):

1. Open call for admins is published (see [call-for-admins.md](governance-call-for-admins.md)).
2. Applicants submit a short expression of interest: name, affiliation, sector experience, why they want to serve, declared conflicts of interest, and time availability.
3. The current operator(s) plus any already-committed volunteers review applications against §3 criteria.
4. A founding cohort of **[3–5]** is confirmed, recorded, and announced.

For **subsequent admins** (once the Collective exists):

1. Any community member may apply or be nominated.
2. The application is circulated to the Collective.
3. The Collective admits by vote at the **["admin membership" decision tier](governance-decision-making.md)**.

## 5. Terms

- **Term length:** **[12 months]**, renewable. Staggered where possible so the whole Collective doesn't turn over at once. _[Confirm.]_
- **Renewal:** by a simple confirmation vote, or lapse if the admin does not wish to continue.
- There is no limit on the number of terms during the interim period.

## 6. Onboarding — when an admin joins

The Technical Steward / existing admins ensure a new admin:

- Reads and agrees to all four governance documents, in writing/recorded.
- Receives the **least access needed for their role** (Admin, Moderator, or Steward scope).
- Enables **2FA** before any access is granted.
- Is added to the admin communication channel and the decision/meeting records.
- Is briefed on current open issues, pending decisions, and the moderation queue.
- Has their declared conflicts of interest logged.

## 7. Offboarding — when an admin leaves

Whether departure is voluntary, end-of-term, or by removal (see [Code of Conduct](governance-code-of-conduct.md)):

- **Access is revoked promptly** — Mastodon roles, server/infra access, DNS, secrets, shared accounts.
- **Credentials are rotated** for anything the person could have known (a security baseline, not a sign of distrust).
- They are removed from admin channels and on-call rotations.
- The change is **recorded in the decision log** and, if appropriate, communicated to the community.
- Knowledge handover (runbooks, in-flight tasks) is completed before access is removed where possible.

## 8. Vacancies & continuity

- If the Collective falls below the minimum of **[3]** admins, recruiting replacements becomes the top priority and routine non-urgent decisions pause.
- At least **[two]** people must always hold infrastructure access (the "bus factor" rule) so the platform never depends on one person. _[Confirm.]_

---

## Changelog

| Version | Date | Change | Decided by |
|---------|------|--------|-----------|
| 0.1 | _[date]_ | Initial draft circulated for debate | _[author]_ |
