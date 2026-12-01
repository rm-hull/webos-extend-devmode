# webOS Extend Dev Mode

`renew.py` keeps LG webOS developer-mode sessions active. It checks each session,
attempts to reset it, and then checks the remaining time.

The script runs continuously. It checks the configured sessions once at startup,
waits for `CHECK_INTERVAL_SECONDS`, and repeats.

Check [lg-webos-session-token.md](./docs/lg-webos-session-token.md) for detailed
instructions on how to obtain a developer session token.

## Docker Compose (recommended)

1. Copy the example environment file:

   ```sh
   cp .env.example .env
   ```

2. Edit `.env` and replace the example session tokens:

   ```dotenv
   LG_SESSION_TOKENS=livingroom:TOKEN_ONE,bedroom:TOKEN_TWO
   ```

   `LG_SESSION_TOKENS` is a comma-separated list of `name:token` entries.
   The name is only used in log output; the token is the session token for that
   webOS device.

3. Pull the published image and start the renewer:

   ```sh
   docker compose pull
   docker compose up -d
   ```

   The `latest` tag points to the image published from the repository's default
   branch. Pull again when you want to update to the latest published image.

4. View the checks and warnings:

   ```sh
   docker compose logs -f
   ```

Stop the service with:

```sh
docker compose down
```

## Run without Docker

Use Python 3 and set the required environment variable:

```sh
export LG_SESSION_TOKENS='livingroom:TOKEN_ONE,bedroom:TOKEN_TWO'
python3 renew.py
```

Stop the process with `Ctrl+C`.