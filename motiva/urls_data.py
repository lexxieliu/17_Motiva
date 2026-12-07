from django.urls import path

from .views_data import checkin_delete, history_api

urlpatterns = [
    path("api/history/", history_api, name="history_api"),
    path("checkins/<int:pk>/delete/", checkin_delete, name="checkin_delete"),
]
