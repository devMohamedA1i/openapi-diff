"""OpenAPI breaking-change detection."""

from .core import Finding, diff_openapi

__version__ = "0.1.0"
__all__ = ["Finding", "diff_openapi"]
