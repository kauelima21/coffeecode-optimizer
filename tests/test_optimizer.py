from __future__ import annotations

import pytest

from coffeecode_optimizer import Optimizer


def test_optimize_emits_core_seo_tags(populated):
    out = populated.render()
    assert "<title>Optimizer Happy</title>" in out
    assert '<meta name="description" content="Compact tag creator"/>' in out
    assert '<meta name="robots" content="index, follow"/>' in out
    assert '<link rel="canonical" href="https://example.com/page/"/>' in out


def test_optimize_emits_open_graph_block(populated):
    out = populated.render()
    assert '<meta property="og:title" content="Optimizer Happy"/>' in out
    assert '<meta property="og:description" content="Compact tag creator"/>' in out
    assert '<meta property="og:url" content="https://example.com/page/"/>' in out
    assert '<meta property="og:image" content="https://example.com/img.jpg"/>' in out


def test_optimize_emits_twitter_block(populated):
    out = populated.render()
    assert '<meta name="twitter:title" content="Optimizer Happy"/>' in out
    assert '<meta name="twitter:description" content="Compact tag creator"/>' in out
    assert '<meta name="twitter:url" content="https://example.com/page/"/>' in out
    assert '<meta name="twitter:image" content="https://example.com/img.jpg"/>' in out


def test_optimize_emits_itemprop_block(populated):
    out = populated.render()
    assert '<meta itemprop="name" content="Optimizer Happy"/>' in out
    assert '<meta itemprop="description" content="Compact tag creator"/>' in out


def test_optimize_no_follow(op):
    op.optimize("t", "d", "https://x", "https://y", follow=False)
    out = op.render()
    assert '<meta name="robots" content="noindex, nofollow"/>' in out


def test_publisher_with_author(op):
    op.publisher("upinside", "robsonvleite")
    out = op.render()
    assert '<meta property="article:publisher" content="https://www.facebook.com/upinside"/>' in out
    assert '<meta property="article:author" content="https://www.facebook.com/robsonvleite"/>' in out


def test_publisher_without_author(op):
    op.publisher("upinside")
    out = op.render()
    assert "article:publisher" in out
    assert "article:author" not in out


def test_open_graph_defaults(op):
    op.open_graph("upinside")
    out = op.render()
    assert '<meta property="og:type" content="article"/>' in out
    assert '<meta property="og:site_name" content="upinside"/>' in out
    assert '<meta property="og:locale" content="pt_BR"/>' in out


def test_open_graph_custom(op):
    op.open_graph("Site", locale="en_US", schema="website")
    out = op.render()
    assert '<meta property="og:type" content="website"/>' in out
    assert '<meta property="og:locale" content="en_US"/>' in out


def test_twitter_card_default(op):
    op.twitter_card("@me", "@site", "example.com")
    out = op.render()
    assert '<meta name="twitter:card" content="summary_large_image"/>' in out
    assert '<meta name="twitter:creator" content="@me"/>' in out
    assert '<meta name="twitter:site" content="@site"/>' in out
    assert '<meta name="twitter:domain" content="example.com"/>' in out


def test_twitter_card_custom(op):
    op.twitter_card("@me", "@site", "example.com", card="summary")
    out = op.render()
    assert '<meta name="twitter:card" content="summary"/>' in out


def test_facebook_app_id(op):
    op.facebook(app_id="1234567")
    out = op.render()
    assert '<meta property="fb:app_id" content="1234567"/>' in out
    assert "fb:admins" not in out


def test_facebook_admins_list(op):
    op.facebook(admins=["111", "222", "333"])
    out = op.render()
    assert out.count('property="fb:admins"') == 3
    for admin_id in ("111", "222", "333"):
        assert f'<meta property="fb:admins" content="{admin_id}"/>' in out


def test_facebook_app_id_takes_precedence_over_admins(op):
    op.facebook(app_id="A1", admins=["111"])
    out = op.render()
    assert "fb:app_id" in out
    assert "fb:admins" not in out


def test_methods_are_chainable(op):
    out = (
        op.optimize("t", "d", "https://u", "https://i")
          .publisher("page")
          .open_graph("site")
          .twitter_card("@a", "@b", "c.com")
          .facebook(app_id="x")
          .render()
    )
    assert "<title>t</title>" in out
    assert "fb:app_id" in out


def test_data_setter_and_attribute_access():
    op = Optimizer()
    op.optimize("My Title", "My Desc", "https://u", "https://i")
    assert op.title == "My Title"
    assert op.description == "My Desc"
    assert op.url == "https://u"
    assert op.image == "https://i"
    assert op.unset_field is None


def test_data_method_returns_namespace():
    op = Optimizer()
    ns = op.data(title="x", description="y", url="z", image="i")
    assert ns.title == "x"
    assert ns.image == "i"


def test_debug_returns_sorted_list(populated):
    items = populated.debug(sort=True)
    assert isinstance(items, list)
    assert items == sorted(items, reverse=True)


def test_debug_unsorted_preserves_insertion_order(op):
    op.optimize("t", "d", "https://u", "https://i")
    items = op.debug(sort=False)
    assert items[0].startswith("<title>")


def test_attribute_values_are_html_escaped(op):
    op.optimize('Title <"&>', 'Desc', 'https://u', 'https://i')
    out = op.render()
    assert '&lt;' in out or '&amp;' in out or '&quot;' in out


def test_render_emits_no_extra_whitespace(populated):
    out = populated.render()
    assert "\n" not in out
    # Tags should be glued: "/><meta" sequence appears between elements.
    assert "/><meta" in out or "><meta" in out
