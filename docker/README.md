This directory contains Docker-related artifacts for QualityPulse.

Changes applied to fix build/run warnings:

- The `version` key was removed from `docker-compose.yml` because modern Docker Compose no longer requires it and it produced a warning.
- A `.env` file was added with development defaults so `docker-compose` no longer warns about unset environment variables. Update the values as needed for your environment; do not commit real secrets.

How to run (from this directory):

```cmd
cd C:\Users\Sakshi\Desktop\qualitypulse\docker
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

Notes:
- If you prefer to keep environment variables elsewhere, you can remove `.env` and instead set environment variables in your shell or CI.
- If you change the build `context` to `docker`, ensure `Dockerfile` COPY paths still reference the correct files.
