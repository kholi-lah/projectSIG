from django.urls import path
from . import views

app_name = 'dashboard_analisis'

urlpatterns = [
    path('', views.wilayah, name='wilayah'),
    path('umkm/', views.umkm, name='umkm'),
    path('bali/', views.bali, name='bali'),
    path('api/wilayah/', views.api_wilayah, name='api_wilayah'),
    path('api/kabkota/', views.api_kabkota, name='api_kabkota'),
    path('api/umkm/', views.api_umkm, name='api_umkm'),
    path('api/bali/', views.api_bali, name='api_bali'),
]
