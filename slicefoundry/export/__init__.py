"""
Export functionality for SliceFoundry.

Provides various export formats for pitch packs.
"""

try:
    from .deck import generate_deck
    __all__ = ["generate_deck"]
except ImportError:
    # python-pptx not installed
    __all__ = []
