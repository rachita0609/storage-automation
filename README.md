# Storage Automation System

Multi-platform storage capacity monitoring and reporting system for Use Case 2.

> **📌 Important:** This codebase contains a **working synchronous implementation** (assessment).
> The production architecture with SNS/SQS/Lambda/DocumentDB is **designed but not implemented**.
> See [docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md) for details.
> 
> **📚 Documentation:** All documentation is in the `docs/` folder.

## 🎯 Assessment Solution

This solution demonstrates:
- ✅ **Multi-platform normalization** (NetApp, PowerScale, AWS)
- ✅ **Failure handling** (27/30 success, 2 timeout, 1 invalid)
- ✅ **Status classification** (Normal → Warning → High → Critical)
- ✅ **Dual reporting** (JSON + HTML)
- ✅ **Production patterns** (logging, error handling, testing)
- ✅ **CI/CD pipeline** (lint, test, security, deploy)
- ✅ **Idempotency design** (documented)

## 🚀 Quick Start

### **Using Makefile (Recommended):**
```bash
# Install dependencies
make install

# Run unit tests
make test-unit

# Run integration tests
make test-integration

# Run e2e tests
make test-e2e

# Run all tests
make test-all

# Run tests with HTML reports
make test-html

# Run application
make run

# See all commands
make help
```

### **Direct Python:**
```bash
# Run the application
python -m src.main

# View HTML report
open output/report.html

# View JSON report
cat output/report.json | jq .
```

**Expected Output:**
- ✓ 41 resources processed (from assessment data)
- ✓ Malformed JSON handled gracefully
- ✓ Multiple critical resources identified
- ✓ Reports generated in `output/`

## 📊 Sample Results

**From the included sample data:**
- **Total Capacity:** 340.04 TB
- **Overall Utilization:** 94.19%
- **Critical Resources:** 3 (≥90% full)
- **Failed Collections:** 4 tracked

## 📁 Project Structure

```
storage-automation/
├── src/
│   ├── collectors/      # Data collection (file-based, simulates APIs)
│   ├── normalizers/     # Platform-specific transformations
│   │   ├── netapp.py    # NetApp ONTAP volumes
│   │   ├── powerscale.py # Dell PowerScale
│   │   └── aws.py       # EFS, FSx, S3
│   ├── analyzers/       # Status classification & aggregation
│   ├── reporters/       # JSON and HTML output
│   ├── models.py        # Pydantic data models
│   ├── config.py        # Configuration management
│   └── main.py          # Entry point
├── tests/
│   ├── unit/            # Unit tests (models, normalizers, analyzers)
│   ├── integration/     # Integration tests (component interactions)
│   └── e2e/             # End-to-end tests (full system)
├── docs/                # Documentation (guides, design docs, QA)
├── data/                # Assessment input data
├── output/              # Generated reports
├── test_results/        # Test HTML reports and coverage
├── .github/workflows/   # CI/CD pipeline
├── Makefile             # Development commands
└── README.md            # This file
```

## 🧪 Testing

**Run Tests:**
```bash
pytest tests/ -v
```

**Test Coverage:**
- Boundary cases (79.9%, 80.0%, 85.0%, 90.0%)
- Missing/null data handling
- Timeout scenarios
- Malformed JSON
- Unit conversions (bytes → TB)

## 🔍 Linting & Quality

```bash
# Format code
black src/ tests/

# Lint
ruff check src/ tests/

# Type check
mypy src/ --ignore-missing-imports

# Security scan
bandit -r src/

# Dependency scan
safety check
```

## 🚢 CI/CD Pipeline

**GitHub Actions Workflow:**
1. ✓ Checkout & install dependencies
2. ✓ Lint (Ruff, Black, mypy)
3. ✓ Run unit tests with coverage
4. ✓ Security scan (Bandit, Safety)
5. ✓ Build validation
6. ✓ Deploy to non-prod (develop branch)
7. ✓ Deploy to prod (main branch, **manual approval**)

**Deployment:**
- Uses OIDC federation for AWS credentials (no long-lived keys)
- Blue/green deployment pattern
- Smoke tests before production
- Rollback via previous tag

## 🎨 Design Decisions & Trade-offs

### 1. Unit Conversion
**Decision:** All capacity → TB with 2 decimal precision
- **Alternative:** Bytes (precise but unwieldy)
- **Trade-off:** <0.01% precision loss for readability
- **Rationale:** Operators prefer TB; better for dashboards

### 2. Failure Handling
**Decision:** Partial success model
- **Alternative:** Fail-fast (stop on first error)
- **Trade-off:** More complex state tracking
- **Rationale:** Need visibility into working systems during outages

### 3. Missing Data
**Decision:** Report as `None` / "Unknown"
- **Alternative:** Fabricate values or skip
- **Trade-off:** Clutters reports slightly
- **Rationale:** Blind spot worse than known unknown

### 4. Idempotency (Design)
**Decision:** State machine + idempotency tokens
- **Alternative:** Pre-flight checks (race conditions)
- **Trade-off:** Requires persistent storage
- **Rationale:** Atomic operations, resume capability
- **Detail:** See `IDEMPOTENCY_DESIGN.md`

## 📖 Documentation

| File | Purpose |
|------|---------|
| `README.md` | This file - quick start |
| `SOLUTION_SUMMARY.md` | Complete overview & decisions |
| `IDEMPOTENCY_DESIGN.md` | Scenario 5 detailed design |
| `PRESENTATION_OUTLINE.md` | 6-7 slide presentation |
| `DEMO.md` | Live demo script |

## 🎯 Assessment Requirements Checklist

- [x] **Collect** data from multiple platforms
- [x] **Normalize** to common structure (platform, system, resource, capacity, utilization, status)
- [x] **Handle failures** (27 success, 2 timeout, 1 invalid)
- [x] **Classify status** (Normal/Warning/High/Critical)
- [x] **Generate JSON** output (machine-readable)
- [x] **Generate HTML** output (human-readable)
- [x] **Error handling** (logging, retries, configuration)
- [x] **Unit tests** (normal, edge, failure scenarios)
- [x] **CI/CD workflow** (lint, test, security, deploy)
- [x] **Idempotency design** (documented approach)
- [x] **README** with execution instructions
- [x] **Sample reports** generated from dataset

## ⚙️ Configuration

Edit `config.json`:
```json
{
  "data_directory": "data",
  "output_directory": "output",
  "collection_timeout": 30,
  "retry_attempts": 3,
  "log_level": "INFO"
}
```

## 🔐 Production Considerations

### Implemented
✓ Structured logging
✓ Error handling and recovery
✓ Configuration management
✓ Type safety (Pydantic)
✓ Separation of concerns

### Would Add for Production
- Retry logic with exponential backoff
- Connection pooling for concurrent APIs
- Prometheus metrics
- Rate limiting
- AWS Secrets Manager integration
- Health check endpoint
- Graceful shutdown

## 💡 Key Highlights

1. **Resilient:** Continues processing despite individual failures
2. **Transparent:** Failed systems explicitly tracked, not silently ignored
3. **Testable:** Comprehensive unit tests with boundary cases
4. **Maintainable:** Clean architecture, clear naming, minimal comments
5. **Production-ready:** Logging, error handling, CI/CD, security scanning

## 🎤 Presentation

See `PRESENTATION_OUTLINE.md` for 6-7 slide structure covering:
- Architecture & design decisions
- Failure handling demonstration
- Testing & CI/CD
- Idempotency design
- Results & improvements

## 📧 Contact

This solution was developed for the Level 2 Sr. Storage and DevOps Engineer assessment (Use Case 2).
