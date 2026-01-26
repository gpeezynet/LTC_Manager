# SnapShare - Tech Stack

## Summary

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Language | Go 1.21+ | Single binary, cross-platform, fast startup |
| Cloud Storage | AWS S3 | Ubiquitous, user likely has account |
| CLI Framework | Cobra | Industry standard for Go CLIs |
| Config Format | TOML | Human-readable, good Go support |

---

## Core Technologies

### Language: Go
**Version**: 1.21+
**Why**:
- Single binary distribution (no runtime dependencies)
- Excellent cross-platform support (macOS + Linux trivial)
- Fast startup time (important for CLI tools)
- Strong concurrency primitives (goroutines for watcher + uploader)
- Good AWS SDK support

**Alternatives Considered**:
- **Rust**: Better performance, but longer compile times and steeper learning curve. Overkill for this use case.
- **Python**: Would require users to have Python installed, virtualenv complexity.
- **Node.js**: Runtime dependency, slower startup.

### CLI Framework: Cobra
**Version**: v1.8+
**Why**:
- De facto standard for Go CLIs (used by kubectl, gh, hugo)
- Built-in help generation
- Subcommand support
- Flag parsing with validation

### Configuration: TOML
**Version**: pelletier/go-toml/v2
**Why**:
- More readable than JSON for config files
- Native comment support
- Good type mapping to Go structs
- Familiar to developers (Cargo.toml, pyproject.toml)

**Alternatives Considered**:
- **YAML**: More complex parsing, whitespace-sensitive
- **JSON**: No comments, verbose

### Cloud Storage: AWS S3
**Version**: aws-sdk-go-v2
**Why**:
- Most users already have AWS accounts
- SDK is well-maintained and documented
- Supports S3-compatible services (MinIO, R2) via custom endpoint

**Alternatives Considered**:
- **Multiple providers**: Adds complexity, can add in v2
- **Cloudflare R2**: Great option but less ubiquitous

---

## Key Libraries

| Package | Purpose | License |
|---------|---------|---------|
| `github.com/spf13/cobra` | CLI framework | Apache 2.0 |
| `github.com/pelletier/go-toml/v2` | TOML parsing | MIT |
| `github.com/aws/aws-sdk-go-v2` | AWS S3 client | Apache 2.0 |
| `github.com/fsnotify/fsnotify` | File system watching | BSD-3 |
| `github.com/stretchr/testify` | Test assertions | MIT |

---

## Infrastructure

### Distribution
**Method**: GitHub Releases + `go install`
**Why**:
- GitHub Releases for prebuilt binaries
- `go install` for developers who have Go
- No server infrastructure needed

### CI/CD: GitHub Actions
**Why**:
- Free for public repos
- Good Go support
- Can build multi-platform binaries
- Matrix builds for testing on multiple OS

### Testing Infrastructure
- **Unit tests**: Go standard library
- **Integration tests**: MinIO in Docker for S3 testing
- **E2E tests**: bats (Bash Automated Testing System)

---

## Development Tools

| Tool | Purpose |
|------|---------|
| `golangci-lint` | Linting (aggregates multiple linters) |
| `gofmt` / `goimports` | Formatting |
| `go test` | Testing |
| `goreleaser` | Release automation |
| `make` | Task runner |

### Makefile Targets
```makefile
build      # Build binary for current OS
test       # Run unit tests
test-int   # Run integration tests (requires Docker)
lint       # Run golangci-lint
fmt        # Format code
install    # Install to GOPATH/bin
release    # Build release binaries (all platforms)
```

---

## Platform Support

| Platform | Priority | File Watcher | Clipboard | Notifications |
|----------|----------|--------------|-----------|---------------|
| macOS (Intel) | P0 | FSEvents | pbcopy | osascript |
| macOS (ARM) | P0 | FSEvents | pbcopy | osascript |
| Linux x64 | P0 | inotify | xclip/xsel | notify-send |
| Windows | P2 | ReadDirectoryChanges | clip.exe | toast |

---

## Decisions Log

### Decision 1: Go over Rust
**Date**: Project inception
**Context**: Need cross-platform CLI with minimal user friction
**Decision**: Use Go for simpler development and faster iteration
**Consequences**:
- Slightly larger binary size than Rust
- Easier to find contributors
- Faster development cycle

### Decision 2: S3-only for v1
**Date**: Project inception
**Context**: Could support multiple cloud providers from start
**Decision**: S3 only, with architecture allowing future expansion
**Consequences**:
- Simpler initial implementation
- Users with GCS/Azure must wait for v2
- Can add providers via interface abstraction

### Decision 3: User's Own Bucket
**Date**: Project inception
**Context**: Could host a central service for uploads
**Decision**: Users provide their own S3 bucket
**Consequences**:
- No server costs or maintenance
- User controls their data
- Slightly more setup friction
- No usage limits imposed by us

### Decision 4: TOML over YAML
**Date**: Config design phase
**Context**: Need human-editable config format
**Decision**: Use TOML for configuration
**Consequences**:
- Clean syntax for simple config
- Native comments for documentation
- Less familiar than YAML to some users
