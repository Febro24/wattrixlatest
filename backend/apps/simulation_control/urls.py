from django.urls import path
from .views import ControlStateView, HouseUpdateView, WeatherUpdateView

urlpatterns = [
    path('state/', ControlStateView.as_view(), name='control-state'),
    path('update-house/', HouseUpdateView.as_view(), name='control-update-house'),
    path('update-weather/', WeatherUpdateView.as_view(), name='control-update-weather'),
]
