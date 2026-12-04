"""Exception classes raised by transversa."""

from __future__ import annotations

__all__ = ["CertificateError", "TransversaError", "ValidationError"]


class TransversaError(Exception):
    """Base class for all errors raised by transversa."""


class ValidationError(TransversaError, ValueError):
    """Raised when an argument, a hypergraph or a graph is invalid."""


class CertificateError(TransversaError):
    """Raised when a certificate fails verification.

    Every recognition result in transversa carries a certificate that can be
    checked independently of the algorithm that produced it. This error means
    that such a check failed, which indicates a bug or a modified result.
    """
