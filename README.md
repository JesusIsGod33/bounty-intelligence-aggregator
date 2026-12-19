# JARVIS Capability Mesh

Free, self-hosted connector for local JARVIS: GitHub REST operations, repository ingestion, MCP tool discovery, and paired remote worker nodes.

## Features
- GitHub repositories, metadata, trees, files, code search, branches, feature-branch commits, draft PRs, rate-limit visibility.
- Repository ingestion as source-only knowledge. Cloned code is never executed automatically.
- MCP stdio server exposing callable tools to JARVIS.
- Paired Windows/Linux/Chromebook worker nodes over a private network with HMAC authentication, replay-window checks, TLS requirement for remote binds, workspace confinement, and fixed task allowlists.
- iPhone PWA UI preview (authenticated controller API not yet implemented). iOS is not a persistent general-purpose compute node.

## Limits and safety
There is no unlimited GitHub access. Token permissions, organization policy, API quotas, and GitHub platform restrictions remain authoritative. Use a least-privilege fine-grained token or GitHub App. Never commit secrets. Do not expose node ports publicly. No arbitrary remote shell, no automatic execution of ingested code, no direct commits to main/master, no automatic merges, and no destructive/admin endpoints.

## Install
Python 3.11+ and Git required. No runtime third-party Python dependencies.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:GITHUB_TOKEN="YOUR_FINE_GRAINED_TOKEN"
python -m jarvis_mesh doctor
python -m jarvis_mesh mcp
```

Configure JARVIS's MCP stdio client to launch `python -m jarvis_mesh mcp` from this directory with `GITHUB_TOKEN` in its environment. See `docs/JARVIS_CONNECT.md`.

## Chromebook worker
Install Python 3.11+ and Git in Crostini, clone this repo, join the same Tailscale/WireGuard private network, set a unique shared secret, configure TLS or Tailscale Serve, then run `python -m jarvis_mesh node`. See `docs/DEVICE_SETUP.md`.

## iPhone
Host `mobile/` on private HTTPS, open in Safari, Add to Home Screen. Use for status and control. iOS background execution is restricted; use Shortcuts for user-invoked approved HTTPS tasks, not continuous compute.

## Tests
```bash
python -m unittest discover -s tests -v
```
