# SnapShare - Screenshot Sharing CLI

## Problem Statement
Developers and designers frequently capture screenshots to share in Slack, GitHub issues, or documentation, but the workflow is clunky: take screenshot, find file, open browser, upload to image host, copy URL, paste. This breaks focus and takes 30+ seconds per share.

## Target Users
- Developers sharing bug screenshots in GitHub issues
- Designers sharing work-in-progress with teammates
- Technical writers adding images to documentation
- Anyone who shares screenshots multiple times per day

Technical level: Comfortable with CLI tools, uses terminal daily.

## Core Value Proposition
SnapShare watches your screenshots folder and automatically uploads new screenshots to S3, copying a shareable URL to your clipboard instantly. Screenshot → URL in under 2 seconds, without leaving your workflow.

## Success Criteria
- Time from screenshot to clipboard URL: < 2 seconds
- Zero manual steps after initial setup
- Works reliably for 100+ screenshots/day without intervention
- URL format is clean and shareable (no auth required to view)

## Constraints
- Must work on macOS and Linux (Windows nice-to-have)
- Must use user's own S3 bucket (no hosted service dependency)
- Single binary distribution preferred
- No GUI required - CLI + background daemon only

## Out of Scope (v1)
- Image optimization/compression before upload
- Multiple cloud providers (S3 only for v1)
- Screenshot annotation or editing
- Web dashboard for managing uploads
- Team/organization features
- Automatic deletion/expiry of old screenshots
