"""Breaking-change detection between OpenAPI 3.x documents."""

from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Finding:
    rule: str
    breaking: bool
    location: str
    message: str

    def to_dict(self):
        return {
            "rule": self.rule,
            "breaking": self.breaking,
            "location": self.location,
            "message": self.message,
        }


def _ops(spec):
    out = {}
    for path, item in ((spec or {}).get("paths") or {}).items():
        for method, operation in (item or {}).items():
            if method.lower() in {"get", "post", "put", "patch", "delete", "head", "options"}:
                out[(path, method.lower())] = operation or {}
    return out


def _schema_of(operation, part):
    if part == "request":
        body = operation.get("requestBody") or {}
        sources = [body]
    else:
        responses = operation.get("responses") or {}
        ordered = sorted(
            responses.items(),
            key=lambda kv: (0 if str(kv[0]).startswith("2") else 1, str(kv[0])),
        )
        sources = [val for _, val in ordered]
    for source in sources:
        content = (source or {}).get("content") or {}
        for media in content.values():
            if isinstance(media, dict) and isinstance(media.get("schema"), dict):
                return media["schema"]
    return {}


def _enum_keys(values):
    return {json.dumps(v, sort_keys=True, default=str) for v in (values or [])}


def _compare_schema(findings, location, part, old_schema, new_schema):
    old_required = set(old_schema.get("required") or [])
    new_required = set(new_schema.get("required") or [])
    for field in sorted(new_required - old_required):
        findings.append(
            Finding(f"{part}_required_added", True, f"{location} {field}", "newly required field")
        )
    for field in sorted(old_required - new_required):
        findings.append(
            Finding(
                f"{part}_required_removed", False, f"{location} {field}", "required field removed"
            )
        )
    old_props = old_schema.get("properties") or {}
    new_props = new_schema.get("properties") or {}
    if part == "response":
        for field in sorted(set(old_props) - set(new_props)):
            findings.append(
                Finding(
                    "response_field_removed", True, f"{location} {field}", "response field removed"
                )
            )
    for field in sorted(set(old_props) & set(new_props)):
        old_type = (old_props[field] or {}).get("type")
        new_type = (new_props[field] or {}).get("type")
        if old_type and new_type and old_type != new_type:
            findings.append(
                Finding(
                    f"{part}_type_changed",
                    True,
                    f"{location} {field}",
                    f"type changed {old_type} -> {new_type}",
                )
            )
        old_enum = _enum_keys((old_props[field] or {}).get("enum"))
        new_enum = _enum_keys((new_props[field] or {}).get("enum"))
        if old_enum and new_enum and old_enum - new_enum:
            findings.append(
                Finding(f"{part}_enum_narrowed", True, f"{location} {field}", "enum narrowed")
            )
        if old_enum and new_enum and new_enum - old_enum:
            findings.append(
                Finding(
                    f"{part}_enum_widened", part == "request", f"{location} {field}", "enum widened"
                )
            )


def diff_openapi(old, new):
    findings = []
    old_ops, new_ops = _ops(old), _ops(new)
    for ident in sorted(set(old_ops) - set(new_ops)):
        findings.append(
            Finding(
                "operation_removed", True, f"{ident[1].upper()} {ident[0]}", "operation removed"
            )
        )
    for ident in sorted(set(new_ops) - set(old_ops)):
        findings.append(
            Finding("operation_added", False, f"{ident[1].upper()} {ident[0]}", "operation added")
        )
    for ident in sorted(set(old_ops) & set(new_ops)):
        location = f"{ident[1].upper()} {ident[0]}"
        for part in ("request", "response"):
            _compare_schema(
                findings,
                location,
                part,
                _schema_of(old_ops[ident], part),
                _schema_of(new_ops[ident], part),
            )
    breaking = [f for f in findings if f.breaking]
    return {
        "ok": not breaking,
        "breaking": len(breaking),
        "findings": [f.to_dict() for f in findings],
    }
