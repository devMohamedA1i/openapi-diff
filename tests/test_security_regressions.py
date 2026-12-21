from sec_openapi_diff.core import diff_openapi


def test_prefers_2xx_response_and_handles_object_enum_values():
    old = {
        "paths": {
            "/items": {
                "get": {
                    "responses": {
                        "400": {
                            "content": {
                                "application/json": {
                                    "schema": {"properties": {"err": {"type": "string"}}}
                                }
                            }
                        },
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "properties": {
                                            "id": {"type": "integer"},
                                            "meta": {"enum": [{"a": 1}, {"a": 2}]},
                                        }
                                    }
                                }
                            }
                        },
                    }
                }
            }
        }
    }
    new = {
        "paths": {
            "/items": {
                "get": {
                    "responses": {
                        "400": {
                            "content": {
                                "application/json": {
                                    "schema": {"properties": {"err": {"type": "string"}}}
                                }
                            }
                        },
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "properties": {
                                            "meta": {"enum": [{"a": 1}]},
                                        }
                                    }
                                }
                            }
                        },
                    }
                }
            }
        }
    }
    res = diff_openapi(old, new)
    rules = {f["rule"] for f in res["findings"]}
    assert "response_field_removed" in rules
    assert "response_enum_narrowed" in rules
