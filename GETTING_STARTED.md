# Bug Bounty Intelligence Aggregator

> Production-grade automation for discovering and tracking bug bounty opportunities across multiple platforms.

## Quick Start

```bash
# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Configure
nano .env  # Add your API keys and Firebase credentials

# Run
python main.py
```

## Architecture

See `AGENTS.md` for the complete governing contract and architecture diagrams.

## Docker

```bash
docker-compose up -d
```

## Production Deployment

See `README.md` for systemd daemon setup.

## Logs

```bash
tail -f logs/main.json | jq '.'
```
