from django.db import models


class Deteccao(models.Model):
    QUALIDADE_CHOICES = [
        ('premium', 'Premium'),
        ('bom', 'Bom'),
        ('ruim', 'Ruim'),
        ('descartavel', 'Descartável'),
    ]
    
    TAMANHO_CHOICES = [
        ('pequeno', 'Pequeno'),
        ('medio', 'Médio'),
        ('grande', 'Grande'),
    ]
    
    tipo_fvl = models.CharField(max_length=100, verbose_name='Tipo FVL')
    qualidade = models.CharField(max_length=20, choices=QUALIDADE_CHOICES, verbose_name='Qualidade')
    confianca = models.FloatField(default=0.0, verbose_name='Confiança')
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name='Criado em')
    tamanho = models.CharField(max_length=20, choices=TAMANHO_CHOICES, verbose_name='Tamanho')
    
    class Meta:
        verbose_name = 'Detecção'
        verbose_name_plural = 'Detecções'
        ordering = ['-criado_em']
    
    def __str__(self):
        return f"{self.tipo_fvl} - {self.qualidade} - {self.tamanho}"


class ImagemTreinamento(models.Model):
    deteccao = models.ForeignKey(Deteccao, on_delete=models.CASCADE, related_name='imagens')
    imagem = models.ImageField(upload_to='treinamento/%Y/%m/%d/', verbose_name='Imagem')
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name='Criado em')
    
    class Meta:
        verbose_name = 'Imagem de Treinamento'
        verbose_name_plural = 'Imagens de Treinamento'
        ordering = ['-criado_em']
    
    def __str__(self):
        return f"Imagem para {self.deteccao.tipo_fvl}"
