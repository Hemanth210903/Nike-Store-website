"""
URL configuration for nike_webstore_api project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

# drf spectacular
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('accounts.urls', namespace='accounts')),
    path('api/products/', include('products.urls', namespace='products')),
    path('api/reviews/', include('reviews.urls', namespace='reviews')),
    path('api/orders/', include('orders.urls', namespace='orders')),
    path('api/payments/', include('payments.urls', namespace='payments')),
    path('api/contact/', include('contact.urls', namespace='contact')),
    path("api/inventory/", include("inventory.urls", namespace="inventory")),

    # OpenAPI schema (JSON/YAML)
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),  # returns OpenAPI JSON by default

    # Interactive documentation (Swagger UI + ReDoc)
    # You can hide these in production by setting DISABLE_SCHEMA_UI=true in environment.
    path("api/schema/swagger/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/schema/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    # Optional: redirect root / to docs if desired in DEBUG
    path("", RedirectView.as_view(pattern_name="swagger-ui", permanent=False)),
]

# Optionally remove the root redirect in production
if getattr(settings, "DISABLE_SCHEMA_UI", False):
    # If DISABLE_SCHEMA_UI is True, remove swagger/redoc routes
    urlpatterns = [ p for p in urlpatterns if p.name not in ("swagger-ui", "redoc")
    ]