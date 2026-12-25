# AUTHENTIQ AI — Test Suite Directory

This directory provides test execution scripts and documentation for the **AUTHENTIQ AI** test suite.

## Test Suites

All automated test modules are located in `backend/tests/`:
1. `test_api.py`: FastAPI endpoint tests, single-modality detection, validation errors.
2. `test_auth.py`: User registration, login, JWT token validation, Google/Firebase auth.
3. `test_multimodal_and_models.py`: Multimodal fusion, PyTorch model inference, forensic signal extractors.
4. `test_phase5_health.py`: Dynamic health check, model discovery, system status endpoints.
5. `test_phase6_hardening.py`: End-to-end authentication lifecycle, edge cases, error boundary validation.
6. `validate_phase2.py`: ELA, spectral acoustic, HPSS harmonic, and noise residual validation.
7. `verify_integrity.py`: End-to-end database, report, and PDF provenance validation.

## Running Tests

From the project root:
```bash
python -m pytest backend/tests -v
```
Or run the runner script:
```bash
python tests/run_tests.py
```
