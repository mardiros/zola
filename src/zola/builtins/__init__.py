"""
Expose reusable builtins for zola templates.

They have to be imported using a directed.
"""

from .functions import url, url_for

__all__ = ["url", "url_for"]
