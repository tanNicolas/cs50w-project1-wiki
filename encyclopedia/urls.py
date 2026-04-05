from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("wiki", views.redirect_wiki),  # To fill this route void
    path("wiki/<str:title>", views.entry, name="entry"),
]
