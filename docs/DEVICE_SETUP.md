# Device setup

## Windows primary controller
Run the MCP stdio server from the local JARVIS host. Keep it local; it is not a network listener. Put the GitHub token in a local secret store/environment.

## Chromebook Spine
1. Enable Linux development environment (Crostini).
2. Install Python 3.11+ and Git.
3. Clone this repository in the Linux container.
4. Join the same Tailscale or WireGuard private network as Windows.
5. Configure a dedicated worker root and a unique random JARVIS_NODE_SHARED_SECRET (48+ random bytes).
6. Configure TLS cert/key, or use Tailscale Serve as TLS termination. Bind only to the Chromebook's private overlay IP.
7. Run `python -m jarvis_mesh node`.
8. Pair the node in the controller registry; do not send the shared secret through an untrusted channel.
9. Keep the Chromebook awake for compute jobs. Crostini may suspend when the device sleeps.

The node accepts only fixed tasks: health, git status, Semgrep, Bandit, Trivy filesystem scan, pytest. It rejects arbitrary shell commands and paths outside its configured workspace.

## iPhone
Host the `mobile/` PWA through HTTPS reachable over your private network. Open in Safari and Add to Home Screen. This is a status/control client. iOS background execution and app sandboxing prevent it from being a reliable general-purpose worker. Apple Shortcuts can invoke explicitly approved HTTPS tasks while the phone is awake.

## Security
Do not expose the worker port to the public internet. Rotate a node secret if a device is lost. Disable paired devices immediately if compromised. Never store secrets in Git.
