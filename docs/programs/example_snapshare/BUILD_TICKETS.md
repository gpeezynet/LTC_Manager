# SnapShare - Build Tickets

## Phase 0: Project Setup
**Goal**: Development environment ready, can build and test

### T0.1: Repository & Tooling
- [ ] Initialize Go module: `go mod init github.com/user/snapshare`
- [ ] Add .gitignore for Go projects
- [ ] Create Makefile with: build, test, lint, install targets
- [ ] Set up GitHub Actions for CI (lint + test on PR)
- **DoD**: `make build` produces binary, `make test` runs tests

### T0.2: Project Structure
- [ ] Create directory structure:
  ```
  cmd/snapshare/main.go
  internal/config/
  internal/watcher/
  internal/uploader/
  internal/clipboard/
  ```
- [ ] Add cobra for CLI framework
- [ ] Stub out main commands (start, stop, status, upload, config, init)
- **DoD**: `snapshare --help` shows all commands

---

## Phase 1: Core Upload Flow
**Goal**: Can manually upload a file to S3 and get URL

### T1.1: Config Loading
- [ ] Define config struct matching TOML spec
- [ ] Load config from ~/.snapshare/config.toml
- [ ] Validate required fields (bucket, region)
- [ ] Expand ~ in paths
- **DoD**: `snapshare config` prints loaded config
- **Acceptance Criteria**:
  - [ ] Missing config file shows helpful error
  - [ ] Invalid TOML shows parse error with line number
  - [ ] Missing required field shows which field

### T1.2: S3 Upload
- [ ] Initialize AWS SDK client with region
- [ ] Support credentials from env vars and ~/.aws/credentials
- [ ] Upload file with public-read ACL
- [ ] Set Content-Type based on extension
- [ ] Generate URL-safe key: `{prefix}{timestamp}-{random}.{ext}`
- **DoD**: `snapshare upload test.png` uploads and prints URL
- **Acceptance Criteria**:
  - [ ] URL is accessible without authentication
  - [ ] Content-Type header correct (image/png for .png)
  - [ ] Custom endpoint works (for MinIO testing)

### T1.3: Clipboard Integration
- [ ] Detect OS (darwin vs linux)
- [ ] macOS: use pbcopy
- [ ] Linux: use xclip (fall back to xsel)
- [ ] Handle clipboard unavailable gracefully
- **DoD**: URL copied to clipboard after upload
- **Acceptance Criteria**:
  - [ ] Works on macOS
  - [ ] Works on Linux with xclip
  - [ ] Shows warning (not error) if clipboard unavailable

---

## Phase 2: File Watcher
**Goal**: Daemon watches directory and uploads new files automatically

### T2.1: File System Watcher
- [ ] Use fsnotify for cross-platform file watching
- [ ] Filter by configured extensions
- [ ] Ignore existing files on startup
- [ ] Debounce file events (500ms default)
- **DoD**: Watcher detects new screenshot, prints path
- **Acceptance Criteria**:
  - [ ] Only triggers on CREATE events, not MODIFY
  - [ ] Ignores .DS_Store, .tmp files
  - [ ] Handles watch directory not existing (waits)

### T2.2: Upload Queue
- [ ] Implement bounded channel queue
- [ ] Worker goroutine processes uploads
- [ ] Retry failed uploads with exponential backoff (1s, 2s, 4s)
- [ ] Skip files that no longer exist
- **DoD**: Multiple rapid screenshots queue and upload in order
- **Acceptance Criteria**:
  - [ ] 10 screenshots taken quickly all upload successfully
  - [ ] Deleted file before upload doesn't cause error
  - [ ] Network failure retries and eventually succeeds

### T2.3: Daemon Mode
- [ ] Daemonize process (detach from terminal)
- [ ] Write PID file to ~/.snapshare/snapshare.pid
- [ ] Handle SIGTERM for graceful shutdown
- [ ] Handle SIGHUP to reload config
- **DoD**: `snapshare start` backgrounds, `snapshare stop` kills
- **Acceptance Criteria**:
  - [ ] `start` when already running shows error
  - [ ] `stop` when not running shows message (not error)
  - [ ] Daemon survives terminal close

---

## Phase 3: Polish & UX
**Goal**: Pleasant to use, helpful errors, ready for daily use

### T3.1: Init Wizard
- [ ] Interactive prompts for bucket, region
- [ ] Detect default screenshots directory per OS
- [ ] Validate S3 access before saving config
- [ ] Create config directory if needed
- **DoD**: New user can run `snapshare init` and be ready
- **Acceptance Criteria**:
  - [ ] Works with no existing config
  - [ ] Warns before overwriting existing config
  - [ ] Tests S3 connection during setup

### T3.2: Status Command
- [ ] Read PID file to check if running
- [ ] Show watch directory and upload count
- [ ] Add --json flag for scripting
- **DoD**: `snapshare status` shows useful info
- **Acceptance Criteria**:
  - [ ] Shows "not running" clearly when stopped
  - [ ] Upload count resets daily

### T3.3: Desktop Notifications
- [ ] macOS: use osascript for notifications
- [ ] Linux: use notify-send
- [ ] Make notifications optional (config flag)
- [ ] Show filename and shortened URL
- **DoD**: Notification appears after successful upload
- **Acceptance Criteria**:
  - [ ] Notification clickable (opens URL) on macOS
  - [ ] No crash if notification system unavailable

### T3.4: Error Handling & Logging
- [ ] Structured logging with levels (debug, info, warn, error)
- [ ] Log to file when configured
- [ ] User-friendly error messages (not stack traces)
- [ ] Include troubleshooting hints in errors
- **DoD**: All error paths have helpful messages
- **Acceptance Criteria**:
  - [ ] AWS auth failure suggests checking credentials
  - [ ] Network errors suggest checking connectivity
  - [ ] Logs include timestamp and context

---

## Phase 4: Distribution
**Goal**: Easy to install on macOS and Linux

### T4.1: Build & Release
- [ ] Cross-compile for darwin/amd64, darwin/arm64, linux/amd64
- [ ] Create GitHub release workflow
- [ ] Generate SHA256 checksums
- [ ] Write installation docs
- **DoD**: `go install github.com/user/snapshare@latest` works
- **Acceptance Criteria**:
  - [ ] Binary runs without Go installed
  - [ ] Version command shows build info

### T4.2: Homebrew Formula (macOS)
- [ ] Create homebrew tap repository
- [ ] Write formula with dependencies
- [ ] Test `brew install user/tap/snapshare`
- **DoD**: macOS users can install via Homebrew

---

## Backlog (Future Phases)
- Image optimization before upload (pngquant, jpegoptim)
- Multiple cloud providers (GCS, Azure Blob, Cloudflare R2)
- Automatic cleanup of old screenshots (local and remote)
- Custom URL shortener integration
- Web dashboard showing upload history
- Team features (shared buckets, usage tracking)
