from __future__ import annotations

import html
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Optional


@dataclass
class _Tag:
    """Internal tag representation. Either an empty meta/link element with
    attributes, or a content tag like ``<title>...</title>``.
    """

    name: str
    attrs: dict[str, str] = field(default_factory=dict)
    content: Optional[str] = None  # When set, renders as <name>content</name>


class MetaTags:
    """Base class with the dynamic ``data`` accessor and rendering primitives.

    The PHP version uses ``SimpleXMLIterator`` plus ``urlencode``/``urldecode``
    to round-trip values through XML safely. This Python version stores tags
    as plain dicts and HTML-escapes attribute values at render time, which is
    both simpler and produces equivalent output.
    """

    _DATA_KEYS = ("title", "description", "url", "image")

    # Group attribute → prefix used by ``optimize`` to emit OG/Twitter blocks.
    _GROUP_TAGS = {"property": "og", "name": "twitter"}

    def __init__(self) -> None:
        # Bypass __setattr__ for internal fields.
        object.__setattr__(self, "_tags", [])
        object.__setattr__(self, "_data", SimpleNamespace())

    # ------------------------------------------------------------------
    # Magic data accessor — mirrors PHP MetaTags::__get / __set / __isset.
    # ------------------------------------------------------------------
    def __setattr__(self, name: str, value: object) -> None:
        if name.startswith("_"):
            object.__setattr__(self, name, value)
        else:
            setattr(self._data, name, value)

    def __getattr__(self, name: str) -> object:
        # __getattr__ runs only when normal lookup fails — safe to delegate.
        if name.startswith("_"):
            raise AttributeError(name)
        return getattr(self._data, name, None)

    def __contains__(self, name: str) -> bool:  # mirrors __isset
        return hasattr(self._data, name)

    # ------------------------------------------------------------------
    # Public API.
    # ------------------------------------------------------------------
    def data(
        self,
        title: Optional[str] = None,
        description: Optional[str] = None,
        url: Optional[str] = None,
        image: Optional[str] = None,
    ) -> SimpleNamespace:
        """Set or read the dynamic data namespace."""
        if title is not None:
            self._data.title = title
        if description is not None:
            self._data.description = description
        if url is not None:
            self._data.url = url
        if image is not None:
            self._data.image = image
        return self._data

    def render(self) -> str:
        return "".join(self._render_tag(t) for t in self._tags)

    def debug(self, sort: bool = True) -> list[str]:
        items = [self._render_tag(t) for t in self._tags]
        if sort:
            items.sort(reverse=True)
        return items

    def meta(self) -> list[_Tag]:
        """Return the underlying tag list (read-only view)."""
        return list(self._tags)

    # ------------------------------------------------------------------
    # Render primitives — protected (intended for subclass use).
    # ------------------------------------------------------------------
    def _build_meta(self, group: str, attributes: dict[str, str]) -> None:
        """Append ``<meta {group}="key" content="value"/>`` for each pair."""
        for key, value in attributes.items():
            self._tags.append(
                _Tag(name="meta", attrs={group: key, "content": str(value)})
            )

    def _build_tag(self, name: str, content: str) -> None:
        self._tags.append(_Tag(name=name, content=str(content)))

    def _build_link(self, rel: str, href: str) -> None:
        self._tags.append(_Tag(name="link", attrs={"rel": rel, "href": href}))

    @staticmethod
    def _filter(value: str) -> str:
        """Sanitize plain-text value before storing as an attribute.

        PHP's ``filter_var($s, FILTER_SANITIZE_SPECIAL_CHARS)`` strips low
        bytes and HTML-escapes ``< > " ' &``. ``html.escape(quote=True)``
        covers the same escaping; we leave low-byte handling to Python's
        normal string semantics.
        """
        return html.escape(value, quote=True)

    @staticmethod
    def _render_tag(tag: _Tag) -> str:
        if tag.content is not None and not tag.attrs:
            return f"<{tag.name}>{tag.content}</{tag.name}>"

        attrs = "".join(
            f' {k}="{html.escape(str(v), quote=True)}"' for k, v in tag.attrs.items()
        )

        if tag.content is None:
            return f"<{tag.name}{attrs}/>"
        return f"<{tag.name}{attrs}>{tag.content}</{tag.name}>"
