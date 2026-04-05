import markdown2
from django.http import HttpRequest
from django.shortcuts import render, redirect

from . import util


def index(request):
    return render(
        request,
        "encyclopedia/index.html",
        {"entries": util.list_entries()},
    )


def entry(request: HttpRequest, title: str):
    # To make it case insensitive
    title_lookups = (
        title.upper(),
        title.lower(),
        title.capitalize(),
    )
    title_match = next(
        (t for t in title_lookups if util.get_entry(t)),
        None,
    )
    if not title_match:
        return render(
            request,
            "encyclopedia/not-found.html",
            {"title": title},
        )
    entry_text = util.get_entry(title_match)
    assert entry_text  # To shut pylance
    md_content = markdown2.markdown(entry_text)
    return render(
        request,
        "encyclopedia/entry.html",
        {
            "md_content": md_content,
            "title": title,
        },
    )


def redirect_wiki(_):
    return redirect("index")
