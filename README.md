# sec-openapi-diff

Detects breaking changes between OpenAPI 3.x specs: removed routes, narrowed types/enums, newly required fields, and removed response fields.
A Python package for application security and software supply-chain safety that runs locally, with a test suite designed to pass completely offline.

## Problem

Contract changes break clients silently. This differ classifies each change as breaking or safe so CI can gate merges.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Diff two specs:

```bash
sec-openapi-diff old.json new.json --fail-on-breaking
```

3. Emit JSON:

```bash
sec-openapi-diff old.json new.json --format json > diff.json
```

## Architecture

Operations are indexed by path/method. Request and response schemas compare required sets, properties, types, and enums. Removed operations and newly required request fields are breaking.

## Usage

```python
from sec_openapi_diff import diff_openapi

print(diff_openapi(old_spec, new_spec)["breaking"])
```

CLI flags: positional `old` and `new`, `--format {text,json}`, and `--fail-on-breaking`.

## License

Apache-2.0. See [LICENSE](LICENSE).
