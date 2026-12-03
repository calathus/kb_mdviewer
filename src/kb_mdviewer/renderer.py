"""Render untrusted Markdown and pass escaped math tokens to the browser."""

import re
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt
from markdown_it.common.utils import escapeHtml
from markupsafe import Markup
from mdit_py_plugins.dollarmath import dollarmath_plugin

from .repository import is_markdown, visible_name


INVALID_ESCAPE = re.compile(r"%(?![0-9a-fA-F]{2})")


def _link_target(href, directory, document_url):
    if "\\" in href or href.startswith("//") or any(ord(char) < 32 for char in href):
        return None
    try:
        target = urlsplit(href)
    except ValueError:
        return None
    if target.scheme:
        if target.scheme in {"http", "https"} and target.netloc:
            return href
        return None
    if target.query or target.path.startswith("/") or INVALID_ESCAPE.search(href):
        return None
    fragment = f"#{quote(target.fragment, safe='%/-._~')}" if target.fragment else ""
    if not target.path:
        return fragment or None

    path = list(directory)
    for segment in target.path.split("/"):
        if segment == ".":
            continue
        if segment == ".." and path:
            path.pop()
            continue
        try:
            name = unquote(segment, errors="strict")
        except UnicodeDecodeError:
            return None
        if not visible_name(name):
            return None
        path.append(name)
    if not path or not is_markdown(path[-1]):
        return None
    return document_url("/".join(path)) + fragment


def _configure_links(state):
    for block in state.tokens:
        if block.type != "inline":
            continue
        tag = "a"
        for token in block.children:
            if token.type == "link_open":
                target = _link_target(token.attrGet("href"), state.env["directory"], state.env["document_url"])
                tag = "a" if target else "span"
                if target:
                    token.attrSet("href", target)
                else:
                    token.tag = tag
                    token.attrs.clear()
            elif token.type == "link_close":
                token.tag = tag


def _image_placeholder(renderer, tokens, index, options, env):
    description = renderer.renderInlineAsText(tokens[index].children, options, env)
    return f'<span class="unsupported-resource">[Image unavailable: {escapeHtml(description)}]</span>'


PARSER = MarkdownIt("commonmark", {"html": False}).enable("table").use(
    dollarmath_plugin, allow_labels=False, allow_space=False, allow_digits=False
)
PARSER.core.ruler.after("inline", "viewer_links", _configure_links)
PARSER.add_render_rule("image", _image_placeholder)


def render_markdown(source, directory, document_url):
    return Markup(PARSER.render(source, {"directory": directory, "document_url": document_url}))
