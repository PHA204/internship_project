from django.urls import path
from . import views

urlpatterns = [
    path('', views.map_view, name='map'),
    path('api/hientrang/', views.api_hientrang, name='api_hientrang'),
    path('api/tim-thua/', views.api_tim_thua),
    path('api/solieu/', views.api_solieu),
]