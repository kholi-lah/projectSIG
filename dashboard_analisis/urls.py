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
    path('api/umkm/simpan/', views.api_umkm_simpan, name='api_umkm_simpan'),
    path('api/umkm/<int:pk>/', views.api_umkm_detail, name='api_umkm_detail'),
    path('api/umkm/<int:pk>/hapus/', views.api_umkm_hapus, name='api_umkm_hapus'),
    path('api/kecamatan/', views.api_kecamatan, name='api_kecamatan'),
    path('api/bali/', views.api_bali, name='api_bali'),
    path('api/bali/opsi/', views.api_bali_opsi, name='api_bali_opsi'),
    path('api/bali/<str:entitas>/simpan/', views.api_bali_simpan, name='api_bali_simpan'),
    path('api/bali/<str:entitas>/<int:pk>/', views.api_bali_detail, name='api_bali_detail'),
    path('api/bali/<str:entitas>/<int:pk>/hapus/', views.api_bali_hapus, name='api_bali_hapus'),
]
