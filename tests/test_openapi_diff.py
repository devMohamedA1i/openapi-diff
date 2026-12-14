import json

from sec_openapi_diff import diff_openapi
from sec_openapi_diff.cli import main


def doc(required, props):
    schema = {"type": "object", "required": required, "properties": props}
    return {
        "openapi": "3.1.0",
        "paths": {
            "/items": {
                "get": {
                    "responses": {
                        "200": {
                            "description": "ok",
                            "content": {"application/json": {"schema": schema}},
                        }
                    }
                }
            }
        },
    }


def test_breaking():
    old = doc(["id"], {"id": {"type": "integer"}, "name": {"type": "string"}})
    new = doc(["id", "email"], {"id": {"type": "string"}, "email": {"type": "string"}})
    report = diff_openapi(old, new)
    rules = {f["rule"] for f in report["findings"]}
    assert report["ok"] is False
    assert "response_required_added" in rules
    assert "response_field_removed" in rules
    assert "response_type_changed" in rules


def test_nonbreaking():
    old = doc(["id"], {"id": {"type": "integer"}})
    new = doc(["id"], {"id": {"type": "integer"}, "extra": {"type": "string"}})
    assert diff_openapi(old, new)["ok"] is True


def test_cli(tmp_path, capsys):
    old_p = tmp_path / "old.json"
    new_p = tmp_path / "new.json"
    old_p.write_text(json.dumps(doc(["id"], {"id": {"type": "integer"}})))
    new_p.write_text(json.dumps({"openapi": "3.1.0", "paths": {}}))
    assert main([str(old_p), str(new_p), "--format", "json", "--fail-on-breaking"]) == 1
    assert '"breaking": 1' in capsys.readouterr().out
