---
title: 'E1-A1: Prepare the D5 source and Cloudflare publication preflight'
type: chore
created: '2026-11-25'
status: done
route: oneshot
review_loop_iteration: 0
context:
  - '{project-root}/apps/leave/docs/activation-next-session.md'
  - '{project-root}/apps/leave/docs/testing/e1-d5-evidence.md'
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
---

<frozen-after-approval reason="follow the authorized next local preparation step">

## Intent

Prepare a private, reproducible D5 source review export and a local
publication preflight for the approved Leave hostname. The current
checkout has unrelated edits and the existing publisher targets Netlify.
Use exact D5 proof bindings where available and identify the extra build
inputs that still need release review. Exercise a synthetic frontend
build and the required same-origin API routing locally.

This is release preparation. Preserve existing worktree sources, Git state,
prior evidence and fixtures. Keep production source signing, CI dispatch,
publication, live provider/device testing and release effects subject to
existing authority. Hosted Reference VERIFY remains separate.

</frozen-after-approval>

## Implementation Notes

- The affected work stays in a new private preparation directory and
  delivery records. Source-bound review inputs come from `proof-x2mjyuyl`.
  The Worker route follows the existing Leave gateway mapping and preserves
  protected response and TLS boundaries.
- Changed files for review are this spec, the Leave activation handoff,
  implementation handoff and factory record, and the private
  [preparation directory](../../.local/e1-d5-cloudflare-preflight-20261125.nPvE8XpY/publication-plan.md).
  That directory contains `prepare-source.py`, `source-review.json`, the
  isolated frontend build and Vite wrapper, `worker.mjs`, `routing.test.mjs`
  and the build/test receipts.
- Rehashed and copied 123 proof-bound files and 11 additional release
  inputs. Node 26.11.1 and Vite 8.3.4 built the frontend with synthetic
  public settings after a private wrapper set Vite's top-level
  `tsconfig` to Leave's config. The direct build and serve-only Oxc
  override both failed at the root TypeScript project references.
- Verified all 134 source hashes in the copy and worktree, and audited
  three synthetic asset files. Four local routing tests passed with the
  mock asset service and mock upstream.
- The installed `cf` expects Build Output v0. Its bundled utility
  and schema assembled the synthetic Worker and assets. The matching
  credential-free `cf deploy --prebuilt --dry-run` passed for
  `machon-leave-preflight`. The test package has no custom domain or
  secondary URL. The release packager and live target still need their
  exact bindings.
- Independent review found two reuse failures. Fresh output directories
  and full asset path/hash checks now guard packaging. Source capture
  now refuses a previously used frame before changing copied files.
  A fresh copy reproduced all 134 bindings, a repeat was refused, a
  modified synthetic asset was refused, and the corrected package passed
  the credential-free Cloudflare dry run. Neither finding was deferred.
- This preparation changes the handoffs and private evidence. Scaffold,
  shared UI, agent context and ADRs require no changes. The product
  worktree and retained proof runs were used read-only.

## Review Triage Log

- Medium. Cloudflare's asset writer preserves existing files on reuse.
  Package in a fresh directory and compare every audited asset before
  copying and after reading the output.
- Medium. Reusing a source directory could change copied inputs and
  stop before updating their manifest. Refuse the directory before the
  first source write.
