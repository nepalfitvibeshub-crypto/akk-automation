# Abul Kalam Kinetix — one-post daily image pipeline

This repository builds one original static fitness graphic or carousel per day for the Abul Kalam Kinetix Facebook Page and Instagram account.

## Daily flow

1. **7:00 PM Nepal time — content preparation and scheduling.** The ChatGPT automation researches one topic, writes and fact-checks a structured post, and commits one JSON file to `content/queue/YYYY-MM-DD/<slot>.json`.
2. **GitHub Actions — image creation.** A push to that queue path triggers the renderer. It creates 1080×1350 PNG artwork, converts it to JPEG for Instagram compatibility, and commits the finished files under `public/YYYY-MM-DD/<slot>/`.
3. **7 PM automation — next-day scheduling.** After verifying the build and the `post.json` status, the automation schedules the image or carousel through the connected Supermetrics publishing connection for approximately 10:00 AM Nepal time the next day.
4. **10:00 AM — publishing verification.** The separate morning task checks the scheduled result and reports any failure. It must not create a second post.

## Content and design

- One post per day, cross-posted once to Facebook and Instagram.
- Rotate between 3-exercise muscle guides, practical fitness education, and original motivation/athlete lessons.
- Hindi/Hinglish captions, simple English exercise terms, useful South Asian/Nepal context.
- Varied palettes, backgrounds and layouts; exact watermark: **ABUL KALAM KINETIX**.
- Exercise guides include three exercises, sets/reps/rest, good-form cues and common mistakes.
- Built-in SVG exercise silhouettes are used when no reviewed art file is supplied. This avoids paid AI-image credits; they are illustrative, not anatomical diagnosis.
- No Reels or videos. Static images/carousels only.
- No music is attached to static feed images. Hindi-only trending audio can be noted separately for optional native-app use.

## Free-first setup

- GitHub Actions renders the graphics from code; the workflow does not call paid image-generation services.
- A Pexels API key is optional. Without it, the renderer uses original vector icons.
- Queue JSON is prepared before the image build. If the queue file is missing, the workflow stops rather than generating an unreviewed post.
- The repository is public so Meta can fetch the committed JPEGs from raw GitHub URLs.
- GitHub Actions and connected publishing quotas are finite; this is not an unlimited-posting promise.

## Queue formats

Supported slots are `guide3d`, `practical`, and `motivation`. Use the matching JSON shape already present in `content/queue/`. The image builder reads the queue file for the date supplied by the workflow event and writes a `post.json` with `status`, `slides`, and the platform captions.

## Manual test

Open the repository's **Actions** tab and run **AKK daily image builder** with a date and slot that already has a queue JSON file. The resulting files appear under `public/<date>/<slot>/`.

The GitHub workflow only creates images. Social publishing is handled by the separate scheduled Supermetrics task to prevent duplicate posts.
