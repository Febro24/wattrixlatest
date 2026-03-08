"""
URL configuration for Wattrix backend.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from backend.apps.energy_trading.views import (
    SimulationCurrentStateView,
    SimulationUpdateHouseView,
)

schema_view = get_schema_view(
    openapi.Info(
        title="Wattrix API",
        default_version='v1',
        description="API documentation for Wattrix - Peer-to-peer renewable energy trading platform",
        terms_of_service="https://www.wattrix.com/terms/",
        contact=openapi.Contact(email="contact@wattrix.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
)

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API Documentation
    path('api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('api/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # API Endpoints
    path('api/users/', include('backend.apps.users.urls')),
    path('api/simulation/current-state/', SimulationCurrentStateView.as_view(), name='simulation-current-state'),
    path('api/simulation/update-house/', SimulationUpdateHouseView.as_view(), name='simulation-update-house'),
    path('api/simulation/control/', include('backend.apps.simulation_control.urls')),
    path('api/energy/', include('backend.apps.energy_trading.urls')),
    path('api/blockchain/', include('backend.apps.blockchain.urls')),
    path('api/marketplace/', include('backend.apps.marketplace.urls')),
    path('api/analytics/', include('backend.apps.analytics.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

