# Device setup

## Windows primary controller
Run the MCP stdio server from the local JARVIS host. Keep it local; it is not a network listener. Put the GitHub token in a local secret store/environment.

## Chromebook Spine
1. Enable Linux development environment (Crostini).
2. Install Python 3.11+ and Git.
3. Clone this repository in the Linux container.
4. Join the same Tailscale or WireGuard private network as Windows.
5. Configure a dedicated worker root and a unique random secret (48+ random bytes) in the Chromebook's JARVIS_NODE_SHARED_SECRET environment variable. Configure the same secret on Windows under a separate local environment variable such as JARVIS_NODE_SECRET_SPINE. The MCP pairing tool receives only the environment-variable name, never the secret value.
6. Either configure a TLS certificate/key and bind to the private overlay IP, or bind the agent to 127.0.0.1 and put Tailscale Serve in front as the HTTPS reverse proxy. Do not expose port 8765 directly.
7. Run `python -m jarvis_mesh node`.
8. Call MCP tool device.pair with name=spine, the Chromebook's private HTTPS address, and secret_env=JARVIS_NODE_SECRET_SPINE. The connector reads the secret from the local Windows MCP process environment. Never paste the secret into chat or commit it.
9. Keep the Chromebook awake for compute jobs. Crostini may suspend when the device sleeps.

The node accepts only fixed tasks: health, git status, Semgrep, Bandit, Trivy filesystem scan, and optionally pytest. Pytest executes repository code and is disabled unless JARVIS_ALLOW_CODE_EXECUTION=1 is explicitly set on that worker. It rejects arbitrary shell commands and paths outside its configured workspace.

## iPhone
The `mobile/` folder is currently a UI preview only; its authenticated controller API is not implemented yet. Host it through private HTTPS, open in Safari, and Add to Home Screen after that API is built. iOS background execution and app sandboxing prevent it from being a reliable general-purpose worker. Apple Shortcuts can invoke explicitly approved HTTPS tasks while the phone is awake.

## Security
Do not expose the worker port to the public internet. Rotate a node secret if a device is lost. Disable paired devices immediately if compromised. Never store secrets in Git.
