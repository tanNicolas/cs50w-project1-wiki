import markdown2
from django.http import HttpRequest
from django.shortcuts import render
from django.views.generic.base import RedirectView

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
        return entry_not_found(
            request=request,
            title=title,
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


def entry_not_found(request: HttpRequest, title: str):
    return render(
        request,
        "encyclopedia/not-found.html",
        {"title": title},
    )


def search(request: HttpRequest):
    title = request.GET.get("q")
    if not title:
        return index(request)
    title = title.strip()
    entries = util.list_entries()
    entries = [e.lower() for e in entries]
    if title.lower() in entries:  # To make it case insensitive again
        return entry(
            request=request,
            title=title,
        )
    possible_entries = [e for e in entries if title in e]
    if not possible_entries:
        return entry_not_found(
            request=request,
            title=title,
        )
    return render(
        request,
        "encyclopedia/didyoumean.html",
        {"possible_entries": possible_entries},
    )
