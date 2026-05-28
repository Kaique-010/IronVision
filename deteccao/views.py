from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
import cv2
import numpy as np
import base64
import json
import os
from django.conf import settings
from .models import Deteccao, ImagemTreinamento
from .forms import DeteccaoForm, ImagemTreinamentoForm
from .services.fvl_service import FVLService
from .services.camera_service import CameraService


def lista_deteccoes(request):
    deteccoes = Deteccao.objects.all().order_by('-criado_em')
    return render(request, 'deteccao/lista_deteccoes.html', {'deteccoes': deteccoes})


def criar_deteccao(request):
    if request.method == 'POST':
        form = DeteccaoForm(request.POST)
        if form.is_valid():
            deteccao = form.save()
            messages.success(request, f'{deteccao.tipo_fvl} cadastrado com sucesso!')
            return redirect('detalhes_deteccao', pk=deteccao.pk)
    else:
        form = DeteccaoForm()
    
    return render(request, 'deteccao/criar_deteccao.html', {'form': form})


def detalhes_deteccao(request, pk):
    deteccao = get_object_or_404(Deteccao, pk=pk)
    imagem_form = ImagemTreinamentoForm()
    
    if request.method == 'POST':
        imagem_form = ImagemTreinamentoForm(request.POST, request.FILES)
        if imagem_form.is_valid():
            imagem = imagem_form.save(commit=False)
            imagem.deteccao = deteccao
            imagem.save()
            messages.success(request, 'Imagem adicionada com sucesso!')
            return redirect('detalhes_deteccao', pk=pk)
    
    return render(request, 'deteccao/detalhes_deteccao.html', {
        'deteccao': deteccao,
        'imagem_form': imagem_form
    })


def deletar_deteccao(request, pk):
    deteccao = get_object_or_404(Deteccao, pk=pk)
    if request.method == 'POST':
        deteccao.delete()
        messages.success(request, f'{deteccao.tipo_fvl} removido com sucesso!')
        return redirect('lista_deteccoes')
    
    return render(request, 'deteccao/deletar_deteccao.html', {'deteccao': deteccao})


def deletar_imagem(request, pk):
    imagem = get_object_or_404(ImagemTreinamento, pk=pk)
    deteccao_pk = imagem.deteccao.pk
    if request.method == 'POST':
        imagem.delete()
        messages.success(request, 'Imagem removida com sucesso!')
        return redirect('detalhes_deteccao', pk=deteccao_pk)
    
    return render(request, 'deteccao/deletar_imagem.html', {'imagem': imagem})


def deteccao_realtime(request):
    """View para detecção em tempo real com câmera"""
    return render(request, 'deteccao/deteccao_realtime.html')


def processar_frame(request):
    """API endpoint para processar frame da câmera"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_data = data.get('image')
            save_result = data.get('save', False)
            
            if image_data:
                # Decodificar imagem base64
                image_data = image_data.split(',')[1]
                nparr = np.frombuffer(base64.b64decode(image_data), np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                # Classificar com FVL service
                fvl_service = FVLService()
                result, confidence = fvl_service.classify(frame)
                
                if result:
                    response_data = {
                        'success': True,
                        'tipo_fvl': result['tipo_fvl'],
                        'qualidade': result['qualidade'],
                        'tamanho': result['tamanho'],
                        'confianca': float(confidence),
                        'classificacao': get_classificacao_from_qualidade(result['qualidade'])
                    }
                    
                    # Salvar resultado se solicitado
                    if save_result:
                        try:
                            # Buscar ou criar deteccao correspondente
                            deteccao, created = Deteccao.objects.get_or_create(
                                tipo_fvl=result['tipo_fvl'],
                                qualidade=result['qualidade'],
                                tamanho=result['tamanho'],
                                defaults={'confianca': float(confidence)}
                            )
                            
                            if not created:
                                deteccao.confianca = float(confidence)
                                deteccao.save()
                            
                            # Salvar imagem de treinamento
                            import os
                            from django.conf import settings
                            import uuid
                            
                            # Salvar imagem temporária
                            temp_filename = f"temp_{uuid.uuid4()}.jpg"
                            temp_path = os.path.join(settings.MEDIA_ROOT, 'temp', temp_filename)
                            os.makedirs(os.path.dirname(temp_path), exist_ok=True)
                            cv2.imwrite(temp_path, frame)
                            
                            # Criar registro de imagem de treinamento
                            imagem = ImagemTreinamento.objects.create(
                                deteccao=deteccao,
                                imagem=f"temp/{temp_filename}"
                            )
                            
                            response_data['saved'] = True
                            response_data['deteccao_id'] = deteccao.pk
                            
                        except Exception as save_error:
                            response_data['saved'] = False
                            response_data['save_error'] = str(save_error)
                    
                    return JsonResponse(response_data)
                else:
                    return JsonResponse({
                        'success': False,
                        'message': 'Nenhuma correspondência encontrada no modelo treinado'
                    })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Método não permitido'})


def get_classificacao_from_qualidade(qualidade):
    """Mapear qualidade para classificação final"""
    mapping = {
        'premium': 'Excelente',
        'bom': 'Bom',
        'ruim': 'Ruim',
        'descartavel': 'Descartável'
    }
    return mapping.get(qualidade, 'Desconhecido')


def capturar_treinamento(request):
    """View para capturar imagens de treinamento pela câmera"""
    return render(request, 'deteccao/capturar_treinamento.html')


def salvar_imagem_treinamento(request):
    """API endpoint para salvar imagem capturada como treinamento"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_data = data.get('image')
            tipo_fvl = data.get('tipo_fvl')
            qualidade = data.get('qualidade')
            tamanho = data.get('tamanho')
            
            if not all([image_data, tipo_fvl, qualidade, tamanho]):
                return JsonResponse({'success': False, 'error': 'Todos os campos são obrigatórios'})
            
            # Decodificar imagem base64
            image_data = image_data.split(',')[1]
            nparr = np.frombuffer(base64.b64decode(image_data), np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Buscar ou criar deteccao
            deteccao, created = Deteccao.objects.get_or_create(
                tipo_fvl=tipo_fvl,
                qualidade=qualidade,
                tamanho=tamanho,
                defaults={'confianca': 0.0}
            )
            
            # Salvar imagem
            import uuid
            temp_filename = f"training_{uuid.uuid4()}.jpg"
            temp_path = os.path.join(settings.MEDIA_ROOT, 'treinamento', temp_filename)
            os.makedirs(os.path.dirname(temp_path), exist_ok=True)
            cv2.imwrite(temp_path, frame)
            
            # Criar registro de imagem de treinamento
            imagem = ImagemTreinamento.objects.create(
                deteccao=deteccao,
                imagem=f"treinamento/{temp_filename}"
            )
            
            total_imagens = deteccao.imagens.count()
            meta_atingida = total_imagens >= 5
            
            return JsonResponse({
                'success': True,
                'message': 'Imagem salva com sucesso',
                'deteccao_id': deteccao.pk,
                'imagem_id': imagem.pk,
                'total_imagens': total_imagens,
                'meta_atingida': meta_atingida
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Método não permitido'})


def verificar_imagens_combinacao(request):
    """API endpoint para verificar quantas imagens existem para uma combinação"""
    if request.method == 'GET':
        tipo_fvl = request.GET.get('tipo_fvl')
        qualidade = request.GET.get('qualidade')
        tamanho = request.GET.get('tamanho')
        
        if not all([tipo_fvl, qualidade, tamanho]):
            return JsonResponse({'count': 0})
        
        try:
            deteccao = Deteccao.objects.filter(
                tipo_fvl=tipo_fvl,
                qualidade=qualidade,
                tamanho=tamanho
            ).first()
            
            if deteccao:
                count = deteccao.imagens.count()
            else:
                count = 0
            
            return JsonResponse({'count': count})
        except Exception as e:
            return JsonResponse({'count': 0})
    
    return JsonResponse({'count': 0})
