# SnapShare - CLI & Config Specification

## Overview
SnapShare is a CLI tool with a background daemon. The "API" consists of:
1. Command-line interface for user interaction
2. Configuration file format
3. Internal events (for potential future extension)

---

## Command-Line Interface

### snapshare start
Start the background watcher daemon.

```bash
snapshare start [--foreground] [--config PATH]
```

**Options**:
| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--foreground`, `-f` | bool | false | Run in foreground (don't daemonize) |
| `--config`, `-c` | path | ~/.snapshare/config.toml | Config file path |

**Output** (success):
```
SnapShare started. Watching: /Users/dev/Screenshots
PID: 12345
```

**Output** (already running):
```
SnapShare is already running (PID: 12345)
```

**Exit codes**:
- `0`: Started successfully
- `1`: Already running
- `2`: Config error

---

### snapshare stop
Stop the background daemon.

```bash
snapshare stop
```

**Output** (success):
```
SnapShare stopped.
```

**Output** (not running):
```
SnapShare is not running.
```

**Exit codes**:
- `0`: Stopped or wasn't running
- `1`: Failed to stop (permission error, etc.)

---

### snapshare status
Check if daemon is running and show stats.

```bash
snapshare status [--json]
```

**Output** (running):
```
SnapShare is running (PID: 12345)
Watching: /Users/dev/Screenshots
Uploads today: 7
Last upload: 2 minutes ago
```

**Output** (not running):
```
SnapShare is not running.
```

**JSON output** (`--json`):
```json
{
  "running": true,
  "pid": 12345,
  "watch_directory": "/Users/dev/Screenshots",
  "uploads_today": 7,
  "last_upload": "2024-01-15T14:30:22Z"
}
```

---

### snapshare upload
Manually upload a file (doesn't require daemon).

```bash
snapshare upload <file> [--no-clipboard]
```

**Arguments**:
| Arg | Type | Required | Description |
|-----|------|----------|-------------|
| `file` | path | yes | File to upload |

**Options**:
| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--no-clipboard` | bool | false | Don't copy URL to clipboard |

**Output**:
```
Uploaded: https://my-screenshots.s3.amazonaws.com/shots/20240115-143022-a7b3.png
URL copied to clipboard.
```

**Exit codes**:
- `0`: Upload successful
- `1`: Upload failed
- `2`: File not found

---

### snapshare config
Show or edit configuration.

```bash
snapshare config [--edit] [--path]
```

**Options**:
| Flag | Description |
|------|-------------|
| `--edit` | Open config in $EDITOR |
| `--path` | Just print config file path |

**Output** (default):
```
Config: ~/.snapshare/config.toml

[watch]
directory = "/Users/dev/Screenshots"
extensions = ["png", "jpg", "jpeg", "gif"]

[s3]
bucket = "my-screenshots"
region = "us-east-1"
prefix = "shots/"
```

---

### snapshare init
Interactive setup wizard.

```bash
snapshare init [--bucket BUCKET] [--region REGION]
```

Creates config file with sensible defaults, prompts for S3 settings.

**Flow**:
```
Welcome to SnapShare!

Screenshots directory [~/Screenshots]:
S3 bucket name: my-screenshots
S3 region [us-east-1]:
Key prefix [shots/]:

Config saved to ~/.snapshare/config.toml
Run 'snapshare start' to begin watching.
```

---

## Configuration File

**Location**: `~/.snapshare/config.toml`

```toml
# SnapShare Configuration

[watch]
# Directory to watch for new screenshots
directory = "~/Screenshots"

# File extensions to watch (case-insensitive)
extensions = ["png", "jpg", "jpeg", "gif"]

# Debounce delay in milliseconds (wait for file to finish writing)
debounce_ms = 500

[s3]
# S3 bucket name (required)
bucket = "my-screenshots"

# AWS region (required)
region = "us-east-1"

# Key prefix for uploaded files (optional)
prefix = "shots/"

# Custom endpoint for S3-compatible services (optional)
# endpoint = "https://minio.example.com"

[upload]
# Number of retry attempts on failure
retries = 3

# Generate shorter URLs using random IDs instead of timestamps
short_urls = false

[notifications]
# Show desktop notifications
enabled = true

# Play sound on upload
sound = false

[logging]
# Log level: debug, info, warn, error
level = "info"

# Log file path (empty = stderr only)
file = ""
```

---

## Internal Event Types

For potential plugins/extensions:

```typescript
interface FileDetectedEvent {
  type: "file_detected";
  path: string;
  size: number;
  timestamp: string;
}

interface UploadStartedEvent {
  type: "upload_started";
  path: string;
  key: string;
}

interface UploadCompletedEvent {
  type: "upload_completed";
  path: string;
  url: string;
  duration_ms: number;
}

interface UploadFailedEvent {
  type: "upload_failed";
  path: string;
  error: string;
  attempt: number;
  will_retry: boolean;
}
```

---

## Error Messages

| Code | Message | Cause |
|------|---------|-------|
| `CONFIG_NOT_FOUND` | Config file not found. Run 'snapshare init'. | Missing ~/.snapshare/config.toml |
| `CONFIG_INVALID` | Invalid config: {details} | TOML parse error or validation failure |
| `S3_AUTH_FAILED` | AWS authentication failed. Check credentials. | Invalid/missing AWS credentials |
| `S3_BUCKET_NOT_FOUND` | Bucket '{name}' not found. | Bucket doesn't exist or no access |
| `S3_UPLOAD_FAILED` | Upload failed: {details} | Network error, permissions, etc. |
| `WATCH_DIR_NOT_FOUND` | Watch directory not found: {path} | Screenshots folder doesn't exist |
| `CLIPBOARD_FAILED` | Failed to copy to clipboard. | xclip/pbcopy not available |
