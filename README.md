# Storage Automation System

Multi-platform storage capacity monitoring and reporting system.

![Tests](https://img.shields.io/badge/tests-48%20passing-success)
![Coverage](https://img.shields.io/badge/coverage-92%25-success)
![Python](https://img.shields.io/badge/python-3.11+-blue)

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python -m src.main

# View reports
open output/report.html          # HTML report
cat output/report.json | jq .    # JSON report

# Run tests
pytest tests/ -v                 # All tests
make test-all                    # Using Makefile
```

---

## Project Structure

```
storage-automation/
├── src/                    # Application source
│   ├── collectors/         # Data collection
│   ├── normalizers/        # Platform-specific transformations
│   ├── analyzers/          # Analysis logic
│   ├── reporters/          # JSON + HTML output
│   ├── models.py           # Data models
│   ├── config.py           # Configuration
│   └── main.py             # Entry point
├── tests/                  # Test suite
│   ├── unit/              # 42 unit tests
│   ├── integration/       # 3 integration tests
│   └── e2e/               # 3 end-to-end tests
├── data/                   # Sample input data
├── output/                 # Generated reports
├── config.json             # Configuration file
└── requirements.txt        # Dependencies
```

---

## Features

- **Multi-platform support:** NetApp ONTAP, Dell PowerScale, AWS (EFS, FSx, S3)
- **Data normalization:** Converts platform-specific formats to common schema
- **Status classification:** Normal (< 80%), Warning (80-84%), High (85-89%), Critical (≥ 90%)
- **Configurable thresholds:** Adjust warning levels in `config.json`
- **Failure handling:** Continues processing despite individual errors
- **Platform detection:** Auto-detects platform from filename or data structure
- **Dual reporting:** JSON (machine-readable) + HTML (human-readable)

---

## Configuration

Edit `config.json` to adjust thresholds and settings:

```json
{
  "data_directory": "data",
  "output_directory": "output",
  "thresholds": {
    "warning": 80,
    "high": 85,
    "critical": 90
  }
}
```

---

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run by type
pytest tests/unit/ -v           # Unit tests only
pytest tests/integration/ -v    # Integration tests only
pytest tests/e2e/ -v           # E2E tests only

# With coverage
pytest tests/ --cov=src

# Using Makefile
make test-all                   # All tests
make test-unit                  # Unit tests
make test-html                  # Generate HTML reports
```

**Test Coverage:** 48 tests, 92% coverage

---

## CI/CD Pipeline

**GitHub Actions Workflows:**
- `quick-check.yml` - Fast linting + unit tests (feature branches)
- `tests.yml` - Full test suite (main/develop)
- `ci.yml` - Tests + security scans + deployment placeholders (main/develop)

---

## Assumptions & Limitations

**Assumptions:**
- Input data is in JSON format
- Platform can be inferred from filename or data structure
- Utilization thresholds are configurable
- Partial success is acceptable (some failures OK)

**Limitations:**
- File-based collection only (not actual API calls)
- Synchronous processing (no concurrency)
- In-memory state (no persistence)
- Deployment is placeholder only (echo commands)

**Production Considerations:**
- Would need async/concurrent API calls
- Retry logic with exponential backoff
- Actual AWS deployment configuration
- Monitoring and alerting

---

## Makefile Commands

```bash
make test-all      # Run all tests
make test-unit     # Unit tests only
make test-e2e      # E2E tests only
make lint          # Check code quality
make format        # Format code
make run           # Run application
make clean         # Clean generated files
make help          # Show all commands
```
---

## Deliverables Included

✅ **Python source code** - `src/` directory  
✅ **Dependencies** - `requirements.txt`  
✅ **Sample data** - `data/` directory  
✅ **Configuration** - `config.json`  
✅ **Unit tests** - 48 tests in `tests/`  
✅ **GitHub Actions** - 3 workflows in `.github/workflows/`  
✅ **Sample reports** - Generated and stored as artifacts
✅ **README**
✅ **Assumptions & limitations**

---

**Built with:** Python 3.11+ • Pytest • Pydantic • Jinja2
