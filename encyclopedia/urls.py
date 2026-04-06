from django.urls import path
from django.views.generic.base import RedirectView

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("wiki/", RedirectView.as_view(url="/"), name="redirect_wiki"),  # To fill this route void
    path("wiki/<str:title>", views.entry, name="entry"),
    path("search/", views.search, name="search"),
    path("new-page/", views.new_page, name="new_page"),
    path("wiki/<str:title>/edit", views.edit_page, name="edit"),
    path("random/", views.random_page, name="random_page")
]
