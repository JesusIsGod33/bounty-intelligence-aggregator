# Repository and local-path ingestion

## GitHub repositories
1. Use `github.list_repositories` to discover repositories visible to the configured GitHub token.
2. Add only explicitly approved `owner/repo` entries to `GITHUB_REPOSITORY_ALLOWLIST`.
3. `repo.ingest` clones/updates an approved repository into the local mesh repository root and writes a file inventory.
4. Repository code is not executed or auto-registered as a callable tool. JARVIS may inspect source, identify candidate functions, and create a reviewed adapter in its own workspace.

Private repositories belonging to the separate Yaz project must remain excluded unless explicitly approved.

## Local folders
Set `JARVIS_INGEST_ROOTS` to one or more approved local directories separated by the OS path separator (semicolon on Windows, colon on Linux/macOS). Then call `local.ingest_path` with a path inside one of those roots. The local index records relative paths, sizes, SHA-256 hashes, and bounded UTF-8 source/document text for RAG. It stays on disk and is never uploaded. Common secret filenames and key/certificate files are excluded. No scripts are executed.

## Making ingested code callable
Ingestion is intentionally knowledge-only. To expose a function as a JARVIS tool, JARVIS must:
- Read the source and its dependencies.
- Identify the callable contract and side effects.
- Create a narrow adapter with typed/validated arguments.
- Add an explicit risk classification and permission gate.
- Add tests and execute them in an isolated environment.
- Register the adapter in JARVIS's existing tool registry/MCP configuration.
Never execute arbitrary discovered code merely because it was indexed.
