# Connect local JARVIS to the mesh

Install Python 3.11+ and Git. From this repository root:

Windows PowerShell:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:GITHUB_TOKEN="YOUR_FINE_GRAINED_PAT"
python -m jarvis_mesh doctor
python -m jarvis_mesh mcp
```

Register the following MCP stdio server in the actual JARVIS MCP configuration (adapt the JSON wrapper to the host's documented config format):

```json
{
  "mcpServers": {
    "jarvis-capability-mesh": {
      "command": "C:\\PATH\\TO\\REPO\\.venv\\Scripts\\python.exe",
      "args": ["-m", "jarvis_mesh", "mcp"],
      "cwd": "C:\\PATH\\TO\\REPO",
      "env": {
        "GITHUB_TOKEN": "SET_IN_LOCAL_SECRET_STORE"
      }
    }
  }
}
```

Never paste a live token into chat or commit it. Prefer a fine-grained PAT scoped to selected repositories. Read operations need metadata/contents read. Feature branch commits require contents write. Draft PR creation requires pull request write. GitHub still enforces token scope and API quotas.

Tools exposed: list repositories, repository metadata, recursive Git tree, code search, rate-limit status, create feature branch, commit a file to a non-default branch, create draft PR, ingest repository.

Ingested code is knowledge only. JARVIS must inspect and test it in a sandbox; the connector does not import or execute arbitrary repo code.
