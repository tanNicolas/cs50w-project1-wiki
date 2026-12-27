import re
import random
from urllib.parse import urlparse, unquote, quote

import markdown2
from django import forms
from django.contrib import messages
from django.http import HttpRequest
from django.shortcuts import redirect, render
from django.urls import reverse

from . import util


class NewEntryForm(forms.Form):
    title = forms.CharField(label="Title")
    content = forms.CharField(
        label="Content",
        widget=forms.Textarea(),
        required=True,
    )


class EditEntryForm(forms.Form):
    content = forms.CharField(
        label="Content",
        widget=forms.Textarea(),
        required=True,
    )


def index(request):
    return render(
        request,
        "encyclopedia/index.html",
        {"entries": util.list_entries()},
    )


def entry(request: HttpRequest, title: str):
    # To make it case insensitive
    title_match = util.get_correctly_cased_title(title)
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
    entries_lower = [e.lower() for e in entries]
    if title.lower() in entries_lower:  # To make it case insensitive
        return entry(
            request=request,
            title=title,
        )
    possible_entries = [e for e in entries if title.lower() in e.lower()]
    if not possible_entries:
        return entry_not_found(
            request=request,
            title=title,
        )
    return render(
        request,
        "encyclopedia/did-you-mean.html",
        {"possible_entries": possible_entries},
    )


def new_page(request: HttpRequest):
    if request.method == "GET":
        return render(
            request,
            "encyclopedia/new-page.html",
            {"form": NewEntryForm()},
        )
    posted_form = NewEntryForm(request.POST)
    if not posted_form.is_valid():
        messages.add_message(
            request,
            messages.ERROR,
            f"Validation Errors!",
        )
        return render(
            request,
            "encyclopedia/new-page.html",
            {"form": posted_form},
        )
    title: str = posted_form.cleaned_data["title"]
    content = posted_form.cleaned_data["content"]
    entries = util.list_entries()
    entries_lower = [e.lower() for e in entries]
    title = re.sub(r"[^A-Za-z0-9\-_~ ]", "", title.strip()) # strip title and allow only unreserved and space chars
    if title.lower() in entries_lower:
        correct_title = util.get_correctly_cased_title(title)
        url = reverse("entry", kwargs={"title": correct_title})
        messages.add_message(
            request,
            messages.ERROR,
            f"Sorry there's already a Wiki page for <b>{correct_title}</b>.\
                You can look at it <a href='{url}'>here</a>.",
        )
        return render(
            request,
            "encyclopedia/new-page.html",
            {"form": posted_form},
        )
    if title.islower():
        title = title.title()  # Default to titled
    content_is_titled = re.match(
        rf"#\s{title}[\r?\n]+",
        content,
        re.IGNORECASE,
    )
    if not content_is_titled:
        content = f"# {title}\n\n{content}"  # To keep the same format of the initial md files across
    util.save_entry(title=title, content=content)
    messages.add_message(
        request,
        messages.SUCCESS,
        "Wiki successfully saved and published.",
    )
    return redirect("entry", title=title)


def edit_page(request: HttpRequest, title: str):
    if request.method == "GET":
        correct_title = util.get_correctly_cased_title(title)
        if not correct_title:
            return entry_not_found(request, title)
        content = util.get_entry(correct_title)
        form = EditEntryForm(initial={"content": content})
        return render(
            request,
            "encyclopedia/edit.html",
            {"title": title, "form": form},
        )
    correct_title = util.get_correctly_cased_title(title)
    if not correct_title:
        return entry_not_found(request, title)
    posted_form = EditEntryForm(request.POST)
    if not posted_form.is_valid():
        messages.add_message(
            request,
            messages.ERROR,
            f"Validation Errors!",
        )
        return render(
            request,
            "encyclopedia/edit.html",
            {"title": title, "form": posted_form},
        )
    updated_content = posted_form.cleaned_data["content"]
    content_is_titled = re.match(
        rf"#\s{title}[\r?\n]+",
        updated_content,
        re.IGNORECASE,
    )
    if not content_is_titled:
        updated_content = f"# {title}\n\n{updated_content}"  # To keep the same format of the initial md files across
    if title.islower():
        title = title.capitalize()
    util.save_entry(title, updated_content)
    messages.add_message(request, messages.SUCCESS, f"<b>{title}</b> entry updated.")
    return redirect("entry", title=title)


def random_page(request: HttpRequest):
    titles = util.list_entries()
    referer = request.META.get("HTTP_REFERER")
    if not referer:
        title = random.choice(titles)
        return redirect("entry", title=title)

    # If coming from a wiki page let's try to not go to that same page
    path = urlparse(referer).path
    title_match = re.search(rf"\/+wiki\/(.+)\/+", path, re.IGNORECASE)
    title = title_match.group(1) if title_match else None
    if not title:
        title = random.choice(titles)
        return redirect("entry", title=title)
    title = unquote(title)  # <-- "%20" to " "
    try:  # Just in case
        titles.remove(title)
    except ValueError:
        pass
    title = random.choice(titles)
    return redirect("entry", title=title)
