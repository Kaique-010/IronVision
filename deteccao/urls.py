from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_deteccoes, name='lista_deteccoes'),
    path('criar/', views.criar_deteccao, name='criar_deteccao'),
    path('capturar-treinamento/', views.capturar_treinamento, name='capturar_treinamento'),
    path('salvar-imagem-treinamento/', views.salvar_imagem_treinamento, name='salvar_imagem_treinamento'),
    path('verificar-imagens-combinacao/', views.verificar_imagens_combinacao, name='verificar_imagens_combinacao'),
    path('detecao-realtime/', views.deteccao_realtime, name='deteccao_realtime'),
    path('processar-frame/', views.processar_frame, name='processar_frame'),
    path('<int:pk>/', views.detalhes_deteccao, name='detalhes_deteccao'),
    path('<int:pk>/deletar/', views.deletar_deteccao, name='deletar_deteccao'),
    path('imagem/<int:pk>/deletar/', views.deletar_imagem, name='deletar_imagem'),
]
