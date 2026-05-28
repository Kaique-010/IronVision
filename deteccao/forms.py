from django import forms
from .models import Deteccao, ImagemTreinamento


class DeteccaoForm(forms.ModelForm):
    class Meta:
        model = Deteccao
        fields = ['tipo_fvl', 'qualidade', 'tamanho']
        widgets = {
            'tipo_fvl': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent',
                'placeholder': 'Ex: Tomate, Alface, Cenoura'
            }),
            'qualidade': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent'
            }),
            'tamanho': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent'
            }),
        }


class ImagemTreinamentoForm(forms.ModelForm):
    class Meta:
        model = ImagemTreinamento
        fields = ['imagem']
        widgets = {
            'imagem': forms.FileInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent',
                'accept': 'image/*'
            })
        }
