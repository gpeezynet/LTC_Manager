# SnapShare - Architecture

## System Overview

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  File Watcher   │────▶│    Uploader     │────▶│   S3 Bucket     │
│  (screenshots/) │     │   (async queue) │     │  (user's AWS)   │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                      │
         │                      ▼
         │              ┌─────────────────┐
         │              │   Clipboard     │
         │              │   (copy URL)    │
         │              └─────────────────┘
         │
         ▼
┌─────────────────┐
│  Config File    │
│ ~/.snapshare    │
└─────────────────┘
```

## Components

### Component 1: File Watcher
- **Responsibility**: Monitor screenshots directory for new image files
- **Inputs**: Directory path from config, file system events
- **Outputs**: New file paths to upload queue
- **Dependencies**: OS file system notifications (inotify on Linux, FSEvents on macOS)

Key behaviors:
- Ignores files that existed before watcher started
- Filters by extension (.png, .jpg, .jpeg, .gif)
- Debounces rapid file changes (screenshot apps sometimes write multiple times)
- Handles directory not existing gracefully (waits for creation)

### Component 2: Upload Queue
- **Responsibility**: Manage async uploads, retry on failure, track state
- **Inputs**: File paths from watcher
- **Outputs**: Upload results (success + URL, or failure + reason)
- **Dependencies**: S3 client, config (bucket, region, credentials)

Key behaviors:
- FIFO queue processing
- Retry failed uploads 3 times with exponential backoff
- Skip files that no longer exist (user deleted before upload)
- Generate unique, URL-safe filenames (timestamp + random suffix)

### Component 3: S3 Client
- **Responsibility**: Upload files to S3 with public-read ACL
- **Inputs**: File path, target key, bucket config
- **Outputs**: Public URL of uploaded object
- **Dependencies**: AWS SDK, credentials from config or environment

Key behaviors:
- Sets Content-Type header based on file extension
- Uses public-read ACL for shareable URLs
- Supports custom endpoint (for S3-compatible services like MinIO)

### Component 4: Clipboard Manager
- **Responsibility**: Copy URL to system clipboard
- **Inputs**: URL string
- **Outputs**: None (side effect: clipboard updated)
- **Dependencies**: OS clipboard API (pbcopy on macOS, xclip on Linux)

Key behaviors:
- Falls back gracefully if clipboard unavailable
- Optionally shows desktop notification on success

### Component 5: Config Manager
- **Responsibility**: Load/save configuration, validate settings
- **Inputs**: Config file path (~/.snapshare/config.toml)
- **Outputs**: Validated config struct
- **Dependencies**: TOML parser

Config structure:
```toml
[watch]
directory = "~/Screenshots"
extensions = ["png", "jpg", "jpeg", "gif"]

[s3]
bucket = "my-screenshots"
region = "us-east-1"
prefix = "shots/"  # optional key prefix

[notifications]
enabled = true
sound = false
```

## Data Flow

1. User takes screenshot → OS saves to ~/Screenshots/Screenshot 2024-01-15.png
2. File Watcher detects new file via FSEvents/inotify
3. Watcher debounces (waits 500ms for file to finish writing)
4. File path pushed to Upload Queue
5. Queue worker picks up job, generates key: `shots/20240115-143022-a7b3.png`
6. S3 Client uploads file with public-read ACL
7. S3 returns URL: `https://my-screenshots.s3.amazonaws.com/shots/20240115-143022-a7b3.png`
8. Clipboard Manager copies URL
9. Desktop notification: "Screenshot uploaded! URL copied."

## State Management
- **Runtime state**: In-memory queue of pending uploads
- **Persistent state**: None required (stateless daemon)
- **Config**: TOML file loaded at startup, reload on SIGHUP

## External Integrations

| Service | Purpose | Auth Method |
|---------|---------|-------------|
| AWS S3 | File storage | IAM credentials (env vars or ~/.aws/credentials) |
| System clipboard | Copy URL | Native OS API |
| Desktop notifications | User feedback | Native OS API (optional) |

## Security Considerations
- AWS credentials never logged or exposed in errors
- Uploaded files are public-read (user must understand this)
- Config file should have restricted permissions (600)
- No sensitive data in filenames (uses generated keys, not original names)

## Scalability Notes
- Single-user tool, scalability not a concern
- Queue prevents overwhelming S3 with concurrent uploads
- Memory usage minimal (only tracks pending uploads)
