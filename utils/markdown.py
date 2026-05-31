import html

import markdown as _md


def md_to_html(text: str) -> str:
    if not text:
        return ""
    text = html.unescape(text)
    return _md.markdown(
        text,
        extensions=[
            "extra",
            "nl2br",
            "sane_lists",
        ],
        extension_configs={
            "codehilite": {
                "css_class": "highlight",
                "guess_lang": False,
            }
        },
    )


def passages_to_html(passages: list) -> list:
    result = []
    for i, passage in enumerate(passages):
        html = md_to_html(passage)
        result.append(html)
    return result
