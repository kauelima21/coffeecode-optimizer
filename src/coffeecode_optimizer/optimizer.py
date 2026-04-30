from __future__ import annotations

from typing import Optional

from .meta_tags import MetaTags


class Optimizer(MetaTags):
    """Fluent builder for SEO and social-sharing meta tags.

    Mirrors the PHP package ``coffeecode/optimizer``. All builder methods
    return ``self`` so calls can be chained, ending with :meth:`render`.
    """

    def optimize(
        self,
        title: str,
        description: str,
        url: str,
        image: str,
        follow: bool = True,
    ) -> "Optimizer":
        """Emit core SEO + Open Graph + Twitter Card + Schema.org tags."""
        self.data(title=title, description=description, url=url, image=image)

        self._build_tag("title", title)
        self._build_meta("name", {"description": description})
        self._build_meta(
            "name",
            {"robots": "index, follow" if follow else "noindex, nofollow"},
        )
        self._build_link("canonical", url)

        for group, prefix in self._GROUP_TAGS.items():
            self._build_meta(
                group,
                {
                    f"{prefix}:title": title,
                    f"{prefix}:description": description,
                    f"{prefix}:url": url,
                    f"{prefix}:image": image,
                },
            )

        self._build_meta(
            "itemprop",
            {
                "name": title,
                "description": description,
                "url": url,
                "image": image,
            },
        )

        return self

    def publisher(self, fb_page: str, fb_author: Optional[str] = None) -> "Optimizer":
        """Emit Facebook publisher (and optional author) tags."""
        self._build_meta(
            "property",
            {"article:publisher": f"https://www.facebook.com/{fb_page}"},
        )
        if fb_author:
            self._build_meta(
                "property",
                {"article:author": f"https://www.facebook.com/{fb_author}"},
            )
        return self

    def open_graph(
        self,
        site_name: str,
        locale: str = "pt_BR",
        schema: str = "article",
    ) -> "Optimizer":
        """Emit Open Graph site/locale/schema tags."""
        self._build_meta(
            "property",
            {
                "og:type": schema,
                "og:site_name": site_name,
                "og:locale": locale,
            },
        )
        return self

    # PHP-style camelCase alias.
    openGraph = open_graph

    def twitter_card(
        self,
        creator: str,
        site: str,
        domain: str,
        card: Optional[str] = None,
    ) -> "Optimizer":
        """Emit Twitter Card metadata. ``card`` defaults to ``summary_large_image``."""
        card = card or "summary_large_image"
        self._build_meta(
            "name",
            {
                "twitter:card": card,
                "twitter:site": site,
                "twitter:creator": creator,
                "twitter:domain": domain,
            },
        )
        return self

    twitterCard = twitter_card

    def facebook(
        self,
        app_id: Optional[str] = None,
        admins: Optional[list[str]] = None,
    ) -> "Optimizer":
        """Emit ``fb:app_id`` OR ``fb:admins`` (mutually exclusive in practice)."""
        if app_id:
            self._tags.append(
                self._meta_tag("property", "fb:app_id", str(app_id))
            )
            return self

        if admins:
            for admin in admins:
                self._tags.append(
                    self._meta_tag("property", "fb:admins", str(admin))
                )
        return self

    @staticmethod
    def _meta_tag(group: str, key: str, value: str):
        from .meta_tags import _Tag

        return _Tag(name="meta", attrs={group: key, "content": value})
