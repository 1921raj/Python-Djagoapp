# fuel_optimizer/urls.py
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('', TemplateView.as_view(template_name='fuel_api/index.html'), name='home'),
    path('api/', include('fuel_api.urls')),  # ✅ IMPORTANT: use include(), do NOT import module directly
]
