# ADR-0065: Machon platform domain

**Status:** Accepted  
**Date:** 2026-10-27  
**Decision owner:** User, explicit domain correction.

## Decision

Use `machon.io` in place of the previously planned `boabab.com` platform domain.
This partially supersedes the hostname direction in
[ADR-0046](./0046-application-availability-and-access-scopes.md); that accepted ADR
remains an immutable historical record. Where platform subdomains are selected,
use the corresponding `machon.io` suffix, including `leave.machon.io` and
`files.leave.machon.io`.

Preserve the later user direction recorded in the
[Scribeswell studies decision log](../../../../_bmad-output/specs/spec-scribeswell-studies/.memlog.md):
the public reader uses `scribeswell.com` and PtS moves to `scribeswell.com/pts`.
The domain correction does not select a replacement for that PtS route. Its
authenticated download origin still needs coordinated routing/cookie validation.

## Impact

- Documentation: this decision governs earlier platform-domain examples and the
  Content ingress planning contract.
- Scaffold and shared UI: use the approved configured origins when implementing
  routing; no generator or UI change is required by this documentation correction.
- Agent context: resolve historical `boabab.com` references through this decision.
- ADR: partially supersedes ADR-0046's platform-domain choice only; existing
  authorization, application ownership and release safety contracts remain binding.

Domain ownership, DNS, certificates, provider callbacks and deployed routing have
not been verified or changed by recording this decision.
