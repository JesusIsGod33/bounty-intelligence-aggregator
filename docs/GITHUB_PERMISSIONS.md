# GitHub permissions

Use a fine-grained PAT or GitHub App installation limited to selected repositories.

- Metadata read: repository discovery/metadata.
- Contents read: files and Git trees.
- Contents write: feature branch file commits.
- Pull requests write: draft PR creation.
- Issues read/write: optional issue workflows (not exposed by this first release).
- Actions read: optional workflow-run inspection (not exposed by this first release).

Exact permissions vary by endpoint, organization policy, and GitHub App/PAT type. The server enforces them. Check `github.rate_limit` rather than assuming unlimited quota.

Not exposed: organization administration, account settings, secrets, billing, credential extraction, repository deletion, permission changes, workflow modification, automatic merge, or unattended bounty submission.
