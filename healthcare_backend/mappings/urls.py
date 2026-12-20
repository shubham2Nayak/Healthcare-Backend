from django.urls import path

from .views import MappingListCreateView, MappingResourceView

urlpatterns = [
    path('', MappingListCreateView.as_view(), name='mapping-list-create'),
    path('<int:resource_id>/', MappingResourceView.as_view(), name='mapping-resource'),
]
