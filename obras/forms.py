from django.forms import inlineformset_factory
from django import forms
from django.utils.text import slugify

from .models import (
    Alternativa, Obra, PaginaATurminha, PaginaQuemSomos,
    PersonagemATurminha, Questao, TermoGlossario, ValorQuemSomos,
)


class ObraForm(forms.ModelForm):
    """
    Cadastro de obra fora do Django Admin (ver README — "Cadastro de
    conteúdo fora do Admin"). Quem acessa esta tela é a equipe da
    cliente (grupo "Equipe editorial" ou superusuário — mesma permissão
    obras.add_obra/change_obra já criada na Fase 4).
    """

    class Meta:
        model = Obra
        # "autor" e "faixa_etaria" continuam existindo no model (e no Django
        # Admin), mas ficam ocultos desta tela de cadastro a pedido da
        # cliente (28/09/2026). "categoria" aparece logo após "titulo".
        # "tempo_limite_segundos" também saiu da tela: o quiz não tem
        # limite de tempo (decisão de 29/10/2026, Fase 7 — não pressionar
        # a criança); o campo fica no model até uma limpeza futura.
        fields = [
            "titulo", "categoria", "slug", "ilustrador", "capa", "imagem_pagina",
            "texto_breve", "texto_completo", "topicos_resumo",
            "ordem", "publicada",
            "atividade_pdf", "resumo_pdf",
        ]
        widgets = {
            "texto_completo": forms.Textarea(attrs={"rows": 8}),
            "topicos_resumo": forms.Textarea(attrs={"rows": 4}),
            "texto_breve": forms.Textarea(attrs={"rows": 2}),
        }

    # Campo declarado fora do Meta (nível da classe ObraForm) — é assim que o
    # Django reconhece um campo de formulário de verdade. Oculto da tela:
    # sempre gerado a partir do título em clean_slug(), abaixo.
    slug = forms.SlugField(
        required=False,
        widget=forms.HiddenInput(),
    )

    def clean_slug(self):
        slug = self.cleaned_data.get("slug")
        if not slug:
            base = slugify(self.cleaned_data.get("titulo") or "")
            slug = base
            i = 2
            consulta = Obra.objects.exclude(pk=self.instance.pk)
            while consulta.filter(slug=slug).exists():
                slug = f"{base}-{i}"
                i += 1
        return slug


# Perguntas de apoio (Questao) vinculadas à obra, direto no mesmo formulário.
QuestaoFormSet = inlineformset_factory(
    Obra, Questao,
    fields=("enunciado", "ordem"),
    widgets={"enunciado": forms.Textarea(attrs={"rows": 2})},
    extra=1, can_delete=True,
)

# Alternativas de uma questão — tela própria (ver obras/views.py
# questao_alternativas), porque formset dentro de formset não é algo
# simples no Django puro sem JavaScript extra.
AlternativaFormSet = inlineformset_factory(
    Questao, Alternativa,
    fields=("texto", "correta"),
    extra=2, can_delete=True,
)

# Glossário Gauchês — lista de termos/definições da obra, editável no
# mesmo formulário (decisão da cliente em reunião de 01/10/2026). Ao
# contrário dos demais formsets deste arquivo (extra=1, um item por
# vez), o Glossário normalmente já nasce com vários termos — por isso
# `extra=10`: dá pra preencher até 10 termos novos numa única vez,
# antes mesmo do primeiro "Salvar" (pedido do usuário em 01/10/2026).
# Linhas extras deixadas em branco são ignoradas (comportamento padrão
# do Django para formsets com `empty_permitted`); se precisar de mais
# de 10 de uma vez, é só salvar e reabrir a edição — aparecem outras
# 10 em branco, além dos termos já salvos.
TermoGlossarioFormSet = inlineformset_factory(
    Obra, TermoGlossario,
    fields=("termo", "definicao", "ordem"),
    widgets={"definicao": forms.Textarea(attrs={"rows": 2})},
    extra=10, can_delete=True,
)


# --------------------------------------------------------------------
# Conteúdo institucional editável — telas de gestão para "Quem somos"
# e "A Turminha" (acréscimo de 29/09/2026, ver obras/models.py).
# --------------------------------------------------------------------

class PaginaQuemSomosForm(forms.ModelForm):
    class Meta:
        model = PaginaQuemSomos
        # Títulos editáveis (*_titulo) desde 11/12/2026 — pedido da
        # cliente ("Quem somos-Alterar.pdf"), junto com as informações
        # da autora; por isso os textos de Missão/Visão ganharam caixas
        # maiores (antes eram frases curtas do Manual de Marca).
        fields = [
            "historia_titulo", "historia_texto", "historia_imagem",
            "missao_titulo", "missao_texto", "missao_imagem",
            "visao_titulo", "visao_texto", "visao_imagem",
            "valores_titulo", "valores_imagem",
        ]
        widgets = {
            "historia_texto": forms.Textarea(attrs={"rows": 10}),
            "missao_texto": forms.Textarea(attrs={"rows": 8}),
            "visao_texto": forms.Textarea(attrs={"rows": 8}),
        }


# Lista de Valores — adicionar/remover/reordenar direto no mesmo
# formulário (decisão da cliente em 29/09/2026), mesmo padrão de
# QuestaoFormSet acima.
ValorQuemSomosFormSet = inlineformset_factory(
    PaginaQuemSomos, ValorQuemSomos,
    fields=("titulo", "tema", "texto", "ordem"),
    widgets={"texto": forms.Textarea(attrs={"rows": 2})},
    extra=1, can_delete=True,
)


class PaginaATurminhaForm(forms.ModelForm):
    class Meta:
        model = PaginaATurminha
        fields = ["texto_introducao", "imagem_grupo"]
        widgets = {
            "texto_introducao": forms.Textarea(attrs={"rows": 3}),
        }


# Lista de Personagens — mesmo padrão de adicionar/remover/reordenar,
# incluindo a imagem de cada um (decisão da cliente em 29/09/2026).
PersonagemATurminhaFormSet = inlineformset_factory(
    PaginaATurminha, PersonagemATurminha,
    fields=("nome", "texto", "imagem", "ordem"),
    widgets={"texto": forms.Textarea(attrs={"rows": 3})},
    extra=1, can_delete=True,
)
