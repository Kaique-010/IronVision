from django.contrib import admin
from .models import Deteccao, ImagemTreinamento


class ImagemTreinamentoInline(admin.TabularInline):
    model = ImagemTreinamento
    extra = 1
    readonly_fields = ('criado_em',)


@admin.register(Deteccao)
class DeteccaoAdmin(admin.ModelAdmin):
    list_display = ('tipo_fvl', 'qualidade', 'tamanho', 'confianca', 'criado_em')
    list_filter = ('qualidade', 'tamanho', 'criado_em')
    search_fields = ('tipo_fvl',)
    readonly_fields = ('criado_em', 'confianca')
    inlines = [ImagemTreinamentoInline]


@admin.register(ImagemTreinamento)
class ImagemTreinamentoAdmin(admin.ModelAdmin):
    list_display = ('deteccao', 'criado_em')
    list_filter = ('criado_em',)
    readonly_fields = ('criado_em',)
