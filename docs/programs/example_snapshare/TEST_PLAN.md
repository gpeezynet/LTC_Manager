# SnapShare - Test Plan

## Testing Strategy

### Unit Tests
- **Coverage Target**: 80% of business logic
- **Framework**: Go standard testing + testify for assertions
- **Location**: `*_test.go` files alongside source

Key areas:
- Config parsing and validation
- Key generation (filename → S3 key)
- Extension filtering
- Debouncing logic

### Integration Tests
- **Scope**: S3 uploads, file watching
- **Framework**: Go testing with MinIO container
- **Location**: `internal/*/integration_test.go`

Key areas:
- Full upload flow to MinIO
- File watcher with real filesystem
- Clipboard operations (platform-specific)

### End-to-End Tests
- **Scope**: Full CLI workflows
- **Framework**: Shell scripts + bats
- **Location**: `test/e2e/`

Key flows:
- Init → Start → Screenshot → Verify URL → Stop
- Manual upload flow
- Error recovery scenarios

---

## Test Cases

### Feature: Configuration

#### TC-001: Load Valid Config
**Preconditions**: Config file exists at ~/.snapshare/config.toml with valid TOML
**Steps**:
1. Run `snapshare config`
**Expected Result**: Config contents displayed without error

#### TC-002: Missing Config File
**Preconditions**: No config file exists
**Steps**:
1. Run `snapshare config`
**Expected Result**: Error message suggesting `snapshare init`, exit code 2

#### TC-003: Invalid TOML Syntax
**Preconditions**: Config file contains `bucket = "unclosed`
**Steps**:
1. Run `snapshare config`
**Expected Result**: Error shows line number with syntax issue

#### TC-004: Missing Required Field
**Preconditions**: Config file missing `bucket` field
**Steps**:
1. Run `snapshare start`
**Expected Result**: Error: "Missing required field: s3.bucket"

#### TC-005: Tilde Expansion in Paths
**Preconditions**: Config has `directory = "~/Screenshots"`
**Steps**:
1. Load config programmatically
**Expected Result**: Path expanded to `/home/user/Screenshots` (or equivalent)

---

### Feature: S3 Upload

#### TC-010: Successful Upload
**Preconditions**: Valid config, AWS credentials, test image file
**Steps**:
1. Run `snapshare upload test.png`
**Expected Result**:
- URL printed to stdout
- URL accessible via HTTP GET
- Content-Type is image/png

#### TC-011: Upload with Custom Prefix
**Preconditions**: Config has `prefix = "screenshots/2024/"`
**Steps**:
1. Run `snapshare upload test.png`
**Expected Result**: URL contains `/screenshots/2024/` in path

#### TC-012: Invalid Credentials
**Preconditions**: AWS_ACCESS_KEY_ID set to invalid value
**Steps**:
1. Run `snapshare upload test.png`
**Expected Result**:
- Error: "AWS authentication failed"
- Suggests checking credentials
- Exit code 1

#### TC-013: Non-existent Bucket
**Preconditions**: Config points to bucket that doesn't exist
**Steps**:
1. Run `snapshare upload test.png`
**Expected Result**: Error mentions bucket name, suggests checking config

#### TC-014: File Not Found
**Preconditions**: None
**Steps**:
1. Run `snapshare upload nonexistent.png`
**Expected Result**: Error: "File not found: nonexistent.png", exit code 2

---

### Feature: File Watcher

#### TC-020: Detect New PNG
**Preconditions**: Daemon running, watching ~/Screenshots
**Steps**:
1. Copy test.png to ~/Screenshots/
**Expected Result**:
- File uploaded within 2 seconds
- URL copied to clipboard
- Notification shown (if enabled)

#### TC-021: Ignore Existing Files on Start
**Preconditions**: ~/Screenshots contains old.png
**Steps**:
1. Run `snapshare start`
2. Wait 5 seconds
**Expected Result**: old.png is NOT uploaded

#### TC-022: Filter by Extension
**Preconditions**: Daemon running, extensions = ["png", "jpg"]
**Steps**:
1. Copy test.txt to ~/Screenshots/
**Expected Result**: File ignored, no upload attempt

#### TC-023: Debounce Rapid Writes
**Preconditions**: Daemon running
**Steps**:
1. Create file that triggers multiple MODIFY events (simulate screenshot app)
**Expected Result**: Only one upload occurs

#### TC-024: Handle Deleted Before Upload
**Preconditions**: Daemon running
**Steps**:
1. Copy large file to trigger watcher
2. Immediately delete the file
**Expected Result**: No error, upload skipped gracefully

---

### Feature: Daemon Lifecycle

#### TC-030: Start When Stopped
**Preconditions**: Daemon not running
**Steps**:
1. Run `snapshare start`
**Expected Result**:
- "SnapShare started" message
- PID file created
- Exit code 0

#### TC-031: Start When Already Running
**Preconditions**: Daemon already running
**Steps**:
1. Run `snapshare start`
**Expected Result**:
- "SnapShare is already running (PID: X)"
- Exit code 1

#### TC-032: Stop When Running
**Preconditions**: Daemon running
**Steps**:
1. Run `snapshare stop`
**Expected Result**:
- "SnapShare stopped"
- PID file removed
- Process terminated

#### TC-033: Stop When Not Running
**Preconditions**: Daemon not running
**Steps**:
1. Run `snapshare stop`
**Expected Result**:
- "SnapShare is not running"
- Exit code 0 (not an error)

#### TC-034: Graceful Shutdown Completes Uploads
**Preconditions**: Daemon running, upload in progress
**Steps**:
1. Run `snapshare stop`
**Expected Result**:
- In-progress upload completes
- Then daemon exits

#### TC-035: Survives Terminal Close
**Preconditions**: None
**Steps**:
1. Open terminal, run `snapshare start`
2. Close terminal
3. Open new terminal, run `snapshare status`
**Expected Result**: Daemon still running

---

### Feature: Clipboard

#### TC-040: Copy URL on macOS
**Preconditions**: macOS, pbcopy available
**Steps**:
1. Run `snapshare upload test.png`
2. Paste from clipboard
**Expected Result**: Pasted text matches printed URL

#### TC-041: Copy URL on Linux
**Preconditions**: Linux, xclip installed
**Steps**:
1. Run `snapshare upload test.png`
2. Run `xclip -selection clipboard -o`
**Expected Result**: Output matches printed URL

#### TC-042: Clipboard Unavailable
**Preconditions**: Linux, xclip not installed, xsel not installed
**Steps**:
1. Run `snapshare upload test.png`
**Expected Result**:
- Upload succeeds
- Warning: "Could not copy to clipboard"
- Exit code still 0

---

## Performance Tests

### Load Test: Rapid Screenshots
- **Scenario**: 20 screenshots taken in 10 seconds
- **Duration**: Until all uploads complete
- **Success Criteria**:
  - All 20 files uploaded
  - No uploads lost or duplicated
  - Memory usage stable (no leak)
  - Total time < 60 seconds

### Stress Test: Large Files
- **Scenario**: Upload 50MB screenshot (4K, uncompressed)
- **Success Criteria**:
  - Upload completes successfully
  - Progress indication (for future: progress bar)
  - No timeout errors

---

## Security Tests

### SEC-001: Credentials Not Logged
**Steps**:
1. Set LOG_LEVEL=debug
2. Run upload with valid credentials
3. Examine log output
**Expected**: No AWS keys or secrets in logs

### SEC-002: Config File Permissions
**Steps**:
1. Run `snapshare init`
2. Check permissions of ~/.snapshare/config.toml
**Expected**: File permissions are 600 (owner read/write only)

### SEC-003: Public URL Access
**Steps**:
1. Upload file
2. Access URL in incognito browser (no AWS auth)
**Expected**: Image displays (confirms public-read ACL)

---

## Manual Test Checklist (Pre-Release)

- [ ] Fresh install on macOS (Intel) works
- [ ] Fresh install on macOS (Apple Silicon) works
- [ ] Fresh install on Ubuntu 22.04 works
- [ ] `snapshare init` wizard completes successfully
- [ ] Screenshot → clipboard URL in < 3 seconds
- [ ] Daemon survives overnight running
- [ ] Helpful error for common issues (bad creds, no bucket)
- [ ] README instructions accurate and complete
