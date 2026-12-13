# ABUL KALAM KINETIX — Daily Post Automation

This repository creates a daily 4:5 fitness infographic with Pillow and publishes it to a Facebook Page and Instagram Professional account through the Meta Graph API.

## Required GitHub Actions secrets

- `META_PAGE_ID`: Facebook Page ID
- `META_PAGE_ACCESS_TOKEN`: Page access token with the required publishing permissions
- `META_IG_USER_ID`: Instagram Professional account ID linked to that Page

Optional repository variable: `META_GRAPH_VERSION` (defaults to `v23.0`).

The workflow runs daily at 13:15 UTC (19:00 Nepal time). You can also run it manually from Actions.

**Important:** The workflow will fail safely until the Meta secrets are configured. Never put access tokens in source files or commit them to this repository. The image is generated locally with Python/Pillow; no paid image-generation API is used.
