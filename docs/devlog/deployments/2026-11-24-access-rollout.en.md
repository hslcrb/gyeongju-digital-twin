# Gyeongju access rollout record

[Source](2026-11-24-access-rollout.ko.md) · English · [日本語](2026-11-24-access-rollout.ja.md)

**2026-11-24 KST**. Website access and GitHub repository visibility were reviewed separately.

## Sequence of changes

1. We switched the GitHub repository from public to private and confirmed the change in Settings and repository metadata. No code or commit history was deleted.
2. The initial repository was empty before it became private; no separate deployment was created.

## Site rollout and verification

- With no confirmed production deployment or domain, we did not create an Access app or deployment tied to this repository.
  - Site verification: not applicable.
- The change does not revoke existing public clones or files already downloaded by browsers. This document stores no authentication accounts or policy identifiers.

## Initial repository state and future criteria

No existing production deployment or model work could be confirmed in the Gyeongju repository. We committed the initial access-change record as documentation only and did not create a public test deployment or temporary domain merely to check a box. The initial deployment checklist included source privacy and authentication on the domain, previews, and actual static model requests.

## Subsequent Gyeongju production deployment

There was no deployment at the time of the initial change. The Gyeongju project was built later, and the new production domain `twin.gyeongju.rhee.life` was connected separately. We first restricted the custom domain, the default Pages address, and per-deployment hash addresses to two accounts and 10-minute sessions. After a successful production rollout, we confirmed 302 responses without authentication for both the homepage and GLBs at each address. The repository remained private. Production commits, verification steps, and remaining work are in the [detailed development log](../DEVLOG.ko.md).
