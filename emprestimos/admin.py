from django.contrib import admin
from .models import Material, Pedido, ItemPedido


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome', 'quantidade_total',
                    'quantidade_indisponivel', 'exige_calibracao', 'ativo')
    search_fields = ('codigo', 'nome')


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'solicitante', 'disciplina', 'data_uso',
                    'data_devolucao_prevista', 'status')
    list_filter = ('status',)
    inlines = [ItemPedidoInline]
