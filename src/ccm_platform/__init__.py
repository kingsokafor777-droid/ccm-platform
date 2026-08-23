"""Deterministic validators for the CCM platform reference artifacts."""

from .validator import PlatformValidationError, validate_repository

__all__ = ["PlatformValidationError", "validate_repository"]
