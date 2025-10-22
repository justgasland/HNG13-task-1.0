# analyzer/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('strings', views.StringsView.as_view(), name='strings'),  # ← no slash
    path('strings/<str:encoded_value>', views.StringDetailView.as_view(), name='string-detail'),  # ← no slash
    path('strings/filter-by-natural-language', views.NaturalLanguageFilterView.as_view(), name='nl-filter'),  # ← no slash
]