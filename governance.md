# Governance & Moderation Policy

## Instance Rules

These rules are configured in the Mastodon Admin panel (Administration → Server Rules) and displayed to all users during registration.

1. **Verify your identity.** All accounts must correspond to a real individual or organization active in or adjacent to the humanitarian sector.
2. **No operational security violations.** Do not share beneficiary PII, GPS coordinates of safe houses, staff movement schedules, or classified security information.
3. **Attribute your sources.** Link to original reports, data, or publications. Do not repost without credit.
4. **No partisan political campaigning.** Advocacy for affected populations is welcome; electoral politics is not.
5. **Respect humanitarian principles.** Content must align with: humanity, impartiality, neutrality, independence.
6. **No spam or commercial promotion.** This is not a marketplace.

---

## Access Model

### Registration

- **Mode:** Approval required (no open registration)
- **Application field:** "Why do you want to join?" — applicants must state their name, organizational affiliation, and reason for joining
- **Review process:** Admin cross-references stated affiliation with LinkedIn / organization website before approving

### Role Identification

Approved users set a custom profile field to indicate their role:

| Field Name | Value | Description |
|------------|-------|-------------|
| `Role` | `Practitioner` | Active humanitarian worker (field, coordination, technical) |
| `Role` | `Donor` | Funding organization representative |
| `Role` | `Observer` | Researcher, journalist, academic, interested public |

Roles are self-declared but validated during application review. Misrepresentation is grounds for account suspension.

### Bot Accounts

Automated accounts are clearly marked as bots and post under dedicated handles:

| Handle | Content Type |
|--------|-------------|
| `@news` | General humanitarian news (12 RSS feeds — ICRC, OCHA, UNHCR, UN News, WFP, WHO, Oxfam, Save the Children, The New Humanitarian, UNICEF, PassBlue, The Guardian) |
| `@press` | MSF press releases via ReliefWeb API |
| `@reports` | Situation reports from ReliefWeb (all organisations) |

---

## Content Moderation

### Content Warnings (CW) Policy

The following content categories **must** use a Content Warning (`spoiler_text`):

- Disaster alerts involving casualties or graphic descriptions
- Conflict-related content referencing violence
- Content involving displacement statistics or mass casualty events
- Images of affected populations (even if anonymized)

Automated bots apply CWs by default for disaster alerts and conflict content.

### Moderation Actions

| Severity | Action | Example |
|----------|--------|---------|
| Minor | Warning via DM | Missing source attribution |
| Moderate | Post deletion + warning | Sharing unverified operational details |
| Severe | Account suspension | OPSEC violation, posting beneficiary PII |
| Critical | Immediate ban + federation report | Hate speech, harassment, illegal content |

### Federation Policy

**Phase 1:** Open federation (default). Monitor incoming content and preemptively block known-bad instances.

**Blocklist sources:**
- Review community-maintained blocklists (e.g., `garden.thebad.space`)
- Monitor reports from seed users
- Admin discretion based on instance content review

**Phase 2+:** Consider allowlist federation if spam/abuse becomes significant.

---

## OPSEC Guidelines for Users

### DO
- Use your professional identity (real name or known professional handle)
- Share published reports, public data, and analysis
- Discuss sector trends, coordination challenges, and lessons learned
- Use Content Warnings for sensitive content

### DO NOT
- Share GPS coordinates of operational sites, safe houses, or warehouses
- Post beneficiary names, photos, or personally identifiable information
- Discuss staff movement schedules or security protocols
- Share internal organizational communications without authorization
- Post unverified intelligence or rumors as fact

### Remember
- This is a **federated** platform — public posts propagate to other servers
- Screenshots can be taken and shared outside the platform
- Treat every public post as potentially visible to anyone on the internet
