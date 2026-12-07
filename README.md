# Storage Automation System

Multi-platform storage capacity monitoring and reporting system.

![Tests](https://img.shields.io/badge/tests-48%20passing-success)
![Coverage](https://img.shields.io/badge/coverage-92%25-success)
![Python](https://img.shields.io/badge/python-3.11+-blue)

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Project Highlights](#-project-highlights)
- [Quick Start](#-quick-start)
- [Sample Results](#-sample-results)
- [Project Structure](#-project-structure)
- [Testing](#-testing)
- [Code Quality & Linting](#-code-quality--linting)
- [CI/CD Pipeline](#-cicd-pipeline)
- [Configuration](#-configuration)
- [Features & Capabilities](#-features--capabilities)
- [Documentation](#-documentation)
- [Makefile Commands](#-available-makefile-commands)
- [Design Decisions](#-key-design-decisions)
- [Production Considerations](#-production-considerations)
- [Sample Output](#-sample-output)
- [Getting Started](#-getting-started-quick-reference)

---

## 📌 Overview

This project provides automated storage capacity monitoring across multiple platforms (NetApp, Dell PowerScale, AWS) with intelligent status classification, failure handling, and dual-format reporting.

**Current State:**
- ✅ **Working Assessment Code** - Synchronous, in-memory implementation
- 📋 **Production Architecture Designed** - Event-driven architecture with SNS/SQS/Lambda/DocumentDB (not implemented)
- 📚 **Full Documentation** - Architecture, design decisions, and guides in `docs/` folder

**Key Features:**
- Multi-platform data normalization
- Configurable utilization thresholds
- Comprehensive test coverage (unit, integration, e2e)
- Automated CI/CD pipelines
- JSON + HTML reporting

## 🎯 Project Highlights

### **What This Project Demonstrates**

**Technical Implementation:**
- Multi-platform data normalization (NetApp ONTAP, Dell PowerScale, AWS EFS/FSx/S3)
- Failure handling with partial success model (processes valid data, logs errors)
- Configurable status classification (Normal/Warning/High/Critical based on thresholds)
- 48 tests with 92% code coverage (unit, integration, e2e)
- 3 GitHub Actions workflows for testing and quality checks

**Architecture & Design:**
- Separation of concerns (collectors, normalizers, analyzers, reporters)
- Type safety using Pydantic models
- Configuration via JSON file (externalized thresholds)
- Makefile with common development tasks
- Documentation in `docs/` folder

**Features:**
- Platform auto-detection from filenames or data structure
- Dual reporting formats (JSON + HTML)
- Linting, formatting, and security scanning
- Test organization (unit/integration/e2e in separate folders)

## 🚀 Quick Start

### **Prerequisites**
```bash
# Python 3.11 or higher
python3 --version

# Install dependencies
pip install -r requirements.txt
```

### **Run the Application**
```bash
# Using Makefile (recommended)
make run

# Or directly
python -m src.main
```

### **View Reports**
```bash
# HTML report (open in browser)
open output/report.html          # macOS
xdg-open output/report.html      # Linux

# JSON report
cat output/report.json | jq .
```

### **Testing**
```bash
# Run all tests (recommended)
make test-all

# Run specific test types
make test-unit           # Fast unit tests only
make test-integration    # Component interaction tests
make test-e2e           # Full system tests

# Generate HTML test reports
make test-html
make test-open          # Opens reports in browser

# Code quality
make lint               # Check linting
make lint-fix           # Auto-fix linting issues
make format             # Format code with Black + Ruff

# See all available commands
make help
```

**Expected Results:**
- 41 resources processed from sample data
- Malformed JSON handled gracefully (1 error logged)
- Reports generated in `output/` directory
- 48 tests passing

## Sample Results

**Processing Results from Included Sample Data:**

| Metric | Value |
|--------|-------|
| **Total Resources** | 41 resources processed |
| **Data Files** | 5 files (1 failed with JSON error) |
| **Total Capacity** | 340.04 TB |
| **Total Used** | 320.31 TB |
| **Overall Utilization** | 94.19% |

**Status Distribution:**
- Critical (≥90%): 11 resources
- High (85-89%): 5 resources
- Warning (80-84%): 5 resources
- Normal (<80%): 20 resources

**Platform Breakdown:**
- NetApp ONTAP: 21 volumes
- Dell PowerScale: 8 quotas  
- AWS: 12 resources (EFS, FSx, S3)

## 📁 Project Structure

```
storage-automation/
├── src/                        # Application source code
│   ├── collectors/             # Data collection layer
│   │   └── file_collector.py  # File-based collector (simulates API calls)
│   ├── normalizers/            # Platform-specific transformations
│   │   ├── base.py             # Base normalizer with common utilities
│   │   ├── netapp.py           # NetApp ONTAP volumes
│   │   ├── powerscale.py       # Dell PowerScale quotas
│   │   └── aws.py              # AWS EFS, FSx Lustre, S3
│   ├── analyzers/              # Analysis and aggregation
│   │   └── storage_analyzer.py # Status classification, aggregation
│   ├── reporters/              # Report generation
│   │   ├── json_reporter.py    # JSON output
│   │   └── html_reporter.py    # HTML dashboard
│   ├── models.py               # Pydantic data models
│   ├── config.py               # Configuration management
│   └── main.py                 # Application entry point
│
├── tests/                      # Test suite
│   ├── conftest.py             # Pytest configuration
│   ├── unit/                   # Unit tests (42 tests)
│   │   ├── test_models.py      # Model validation and status classification
│   │   ├── test_normalizers.py # Platform normalizers
│   │   ├── test_analyzer.py    # Analyzer logic
│   │   └── test_collectors.py  # Collector functionality
│   ├── integration/            # Integration tests (3 tests)
│   │   └── test_collection_pipeline.py # End-to-end data flow
│   └── e2e/                    # End-to-end tests (3 tests)
│       └── test_full_system.py # Full system with reports
│
├── docs/                       # Documentation
│   ├── IMPLEMENTATION_STATUS.md
│   ├── MAKEFILE_GUIDE.md
│   ├── DEMO.md
│   └── ... (15+ documentation files)
│
├── data/                       # Sample assessment data
│   ├── netapp_storage.json
│   ├── powerscale_storage.json
│   ├── aws_storage.json
│   └── malformed.json
│
├── output/                     # Generated application reports
│   ├── report.json             # Machine-readable report
│   └── report.html             # Human-readable dashboard
│
├── test_results/               # Test artifacts
│   ├── test_report.html        # Pytest HTML report
│   ├── junit.xml               # JUnit XML for CI/CD
│   └── coverage_html/          # Coverage report
│
├── .github/workflows/          # CI/CD pipelines
│   ├── tests.yml               # Main test workflow (unit + integration + e2e)
│   ├── ci.yml                  # Full CI/CD with deployment
│   ├── quick-check.yml         # Fast checks for feature branches
│   └── scheduled-tests.yml     # Daily automated testing
│
├── config.json                 # Application configuration
├── Makefile                    # Development automation
├── pyproject.toml              # Python project configuration
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🧪 Testing

### **Test Organization**

The project follows a three-tier testing strategy:

```
tests/
├── unit/            # 42 tests - Isolated component testing
├── integration/     #  3 tests - Component interaction testing
└── e2e/             #  3 tests - Full system testing
                     ─────────
                     48 total tests
```

### **Run Tests**

```bash
# Run all tests (recommended)
make test-all                # All 48 tests

# Run by type
make test-unit              # 42 unit tests (fast)
make test-integration       # 3 integration tests
make test-e2e              # 3 e2e tests + generate reports

# With HTML reports and coverage
make test-html             # Generates reports in test_results/
make test-open             # Opens reports in browser
```

### **Test Coverage**

**Coverage:** 92% (386 statements, 29 missed)

**What's Tested:**
- ✅ **Threshold boundaries** (79.9%, 80.0%, 84.9%, 85.0%, 89.9%, 90.0%)
- ✅ **Missing/null data** handling
- ✅ **Malformed JSON** recovery
- ✅ **Platform detection** (filename & data structure inference)
- ✅ **Unit conversions** (bytes, KB, MB, GB, TB, TiB, GiB)
- ✅ **Status classification** with configurable thresholds
- ✅ **Multi-platform normalization** (NetApp, PowerScale, AWS)
- ✅ **Report generation** (JSON + HTML)
- ✅ **End-to-end pipeline** (collector → normalizer → analyzer → reports)

### **Test Files**

| File | Tests | Purpose |
|------|-------|---------|
| `test_models.py` | 12 | Pydantic models, status classification |
| `test_normalizers.py` | 20 | NetApp, PowerScale, AWS normalizers |
| `test_analyzer.py` | 7 | Aggregation and analysis logic |
| `test_collectors.py` | 3 | File collection and platform detection |
| `test_collection_pipeline.py` | 3 | Multi-platform integration |
| `test_full_system.py` | 3 | Full system with reports |

## 🔍 Code Quality & Linting

### **Using Makefile (Recommended)**

```bash
# Check linting
make lint                    # Ruff + mypy (read-only)

# Auto-fix linting issues
make lint-fix               # Fixes Ruff issues automatically

# Format code
make format                 # Black + Ruff (auto-fix)

# Check formatting only
make format-check           # Black --check (no changes)

# Security scans
make security              # Bandit + Safety
```

### **Direct Commands**

```bash
# Format code
python3 -m black src/ tests/

# Lint
python3 -m ruff check src/ tests/

# Auto-fix linting
python3 -m ruff check --fix --unsafe-fixes src/ tests/

# Type check
python3 -m mypy src/ --ignore-missing-imports

# Security scan
bandit -r src/

# Dependency scan
safety check
```

### **Tools Used**

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Black** | Code formatting | `pyproject.toml` |
| **Ruff** | Fast Python linting | `pyproject.toml` |
| **mypy** | Type checking | `pyproject.toml` |
| **Bandit** | Security vulnerability scanning | Built-in |
| **Safety** | Dependency vulnerability scanning | Built-in |

## 🚢 CI/CD Pipeline

### **GitHub Actions Workflows**

The project uses **3 automated workflows**:

#### **1. Quick Check** (`quick-check.yml`)
**Triggers:** Feature branches, PRs, Manual
```
✅ Linting (Ruff)
✅ Unit tests only
```
**Purpose:** Fast feedback on feature branches

#### **2. Tests** (`tests.yml`)
**Triggers:** Push to main/develop, PRs, Manual
```
✅ Unit Tests (Python 3.11)
✅ Integration Tests (Python 3.11)
✅ End-to-End Tests (Python 3.11)
   └── Uploads test results + application reports
```
**Purpose:** Comprehensive test suite

#### **3. CI/CD Pipeline** (`ci.yml`)
**Triggers:** Push to main/develop, Manual
```
✅ Linting (Ruff + mypy)
✅ All tests
✅ Security scans (Bandit + Safety)
✅ Coverage report
✅ Build validation
✅ Placeholder deployment steps
```
**Purpose:** Full quality gate

### **Workflow Strategy**

| Branch Type | Runs | Why |
|-------------|------|-----|
| **Feature branches** | quick-check only | Fast feedback, saves Actions minutes |
| **develop** | tests + ci (non-prod deploy) | Full validation + staging deployment |
| **main** | tests + ci (prod deploy) | Full validation + production deployment |

### **Deployment**

**Current State:** Deployment steps in `ci.yml` are placeholder `echo` commands only. The workflow structure is in place, but actual AWS deployment is not implemented.

**Designed (Not Implemented):**
- OIDC federation for temporary AWS credentials
- Blue/green deployment pattern
- Smoke tests before cutover
- Automatic rollback capability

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

All documentation is located in the `docs/` folder:

### **Core Documentation**
| File | Purpose |
|------|---------|
| `README.md` | This file - project overview |
| `docs/IMPLEMENTATION_STATUS.md` | Current vs designed architecture |
| `docs/SOLUTION_SUMMARY.md` | Complete solution overview |
| `docs/DEMO.md` | Live demonstration script |

### **Technical Guides**
| File | Purpose |
|------|---------|
| `docs/MAKEFILE_GUIDE.md` | Comprehensive Makefile documentation |
| `docs/QUICK_CONFIG_EXAMPLE.md` | Configuration examples |
| `docs/DESIGN_DECISIONS.md` | Architecture and design rationale |

### **Additional Resources**
- `docs/IDEMPOTENCY_DESIGN.md` - Idempotency implementation details
- `docs/PRESENTATION_OUTLINE.md` - Presentation structure
- Plus 10+ other design and Q&A documents

## Features

### **Core Functionality**
- Multi-platform support: NetApp, PowerScale, AWS (EFS, FSx, S3)
- Data normalization to common schema
- Status classification: Normal → Warning → High → Critical
- Configurable thresholds via `config.json`
- Failure handling with partial success model
- Platform auto-detection from filename or data structure
- Dual reporting: JSON + HTML

### **Testing**
- 48 tests: Unit (42) + Integration (3) + E2E (3)
- 92% code coverage
- Separate test suites (unit/integration/e2e)
- Boundary case testing
- Error scenario handling

### **CI/CD**
- 3 GitHub Actions workflows
- Code quality checks (linting, formatting, type checking)
- Security scanning (Bandit, Safety)
- Makefile with development commands

### **Code Quality**
- Structured logging
- JSON configuration
- Type safety with Pydantic
- Error handling
- Documentation in `docs/` folder

## ⚙️ Configuration

### **Application Configuration** (`config.json`)

```json
{
  "data_directory": "data",
  "output_directory": "output",
  "collection_timeout": 30,
  "retry_attempts": 3,
  "retry_backoff": 2,
  "log_level": "INFO",
  "thresholds": {
    "warning": 80,
    "high": 85,
    "critical": 90
  }
}
```

### **Configurable Thresholds** ⚙️

The utilization status classification is **fully configurable**:

| Status | Default Threshold | Description |
|--------|------------------|-------------|
| **NORMAL** | < 80% | Healthy utilization |
| **WARNING** | 80-84% | Approaching capacity |
| **HIGH** | 85-89% | Action recommended |
| **CRITICAL** | ≥ 90% | Immediate attention required |

**To adjust thresholds:**
Edit `config.json` and change values in the `thresholds` section. Changes take effect immediately on next run.

**Example:** Stricter thresholds for production systems:
```json
{
  "thresholds": {
    "warning": 70,
    "high": 80,
    "critical": 85
  }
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

## Makefile Commands

```bash
# Testing
make test-unit              # Unit tests only
make test-integration       # Integration tests only
make test-e2e              # E2E tests only
make test-all              # All 48 tests
make test-html             # Generate HTML reports

# Code Quality
make lint                  # Check linting
make lint-fix              # Auto-fix linting
make format                # Format code

# Application
make run                   # Run application
make clean                 # Clean generated files

# Development
make install               # Install dependencies
make help                  # List all commands
```

## 🎯 Key Design Decisions

### **1. Configurable Thresholds**
**Decision:** Externalize utilization thresholds to `config.json`
- **Why:** Different environments need different warning levels
- **Benefit:** Operations can adjust without code changes

### **2. Three-Tier Testing**
**Decision:** Separate unit, integration, and e2e tests
- **Why:** Balance speed and coverage
- **Benefit:** Fast feedback (unit) + comprehensive validation (e2e)

### **3. Platform Auto-Detection**
**Decision:** Infer platform from filename and data structure
- **Why:** Simplifies data collection process
- **Benefit:** No manual platform tagging required

### **4. Partial Success Model**
**Decision:** Continue processing despite individual failures
- **Why:** Need visibility into working systems during outages
- **Benefit:** Reports show 27/30 success rather than failing entirely

### **5. Dual Reporting**
**Decision:** Generate both JSON and HTML reports
- **Why:** Serve both automation and human users
- **Benefit:** Machine-readable + operator-friendly

## 🔐 Production Considerations

### **Currently Implemented** ✅
- Structured logging with appropriate levels
- Comprehensive error handling and recovery
- Configuration management via JSON
- Type safety using Pydantic models
- Separation of concerns (clean architecture)
- Automated testing and CI/CD
- Security scanning in pipeline

### **Would Add for Real Production** 📋
- Async/await for concurrent API calls
- Retry logic with exponential backoff
- Connection pooling for API clients
- Prometheus metrics export
- Rate limiting per platform
- AWS Secrets Manager integration
- Health check endpoint (HTTP)
- Graceful shutdown handling
- Distributed tracing (OpenTelemetry)

## Sample Output

**Console Output:**
```
INFO - Starting storage automation pipeline
INFO - Successfully collected: netapp_storage
ERROR - JSON decode error for malformed_response
INFO - Successfully collected: powerscale_storage
INFO - Successfully collected: aws_storage_no_ebs
INFO - Collected data from 5 systems
INFO - Normalized 21 resources from netapp_storage
INFO - Normalized 8 resources from powerscale_storage
INFO - Normalized 12 resources from aws_storage_no_ebs
INFO - Analysis complete: 41 resources processed
INFO - At-risk resources: 21, Critical: 11, Failed: 1
INFO - JSON report generated: output/report.json
INFO - HTML report generated: output/report.html
```

**Report Structure (JSON):**
```json
{
  "summary": {
    "total_resources": 41,
    "total_capacity_tb": 340.04,
    "total_used_tb": 320.31,
    "overall_utilization_percent": 94.19
  },
  "status_breakdown": {
    "critical": 11,
    "high": 5,
    "warning": 5,
    "normal": 20
  }
}
```
(Numbers vary based on sample data)

## 🚀 Getting Started (Quick Reference)

```bash
# 1. Clone and install
git clone https://github.com/rachita0609/storage-automation.git
cd storage-automation
pip install -r requirements.txt

# 2. Run tests
make test-all

# 3. Run application
make run

# 4. View reports
open output/report.html
```

## 📚 Additional Resources

- **Full Documentation:** See `docs/` folder for detailed guides
- **Demo Script:** `docs/DEMO.md` for step-by-step walkthrough
- **Design Rationale:** `docs/DESIGN_DECISIONS.md` for architecture details
- **Makefile Guide:** `docs/MAKEFILE_GUIDE.md` for all available commands

---

**Built with:** Python 3.11+ • Pytest • Pydantic • Jinja2 • GitHub Actions
