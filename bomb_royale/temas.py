from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .configuracoes import IMAGEM_FUNDO, PASTA_FUNDOS


@dataclass(frozen=True)
class TemaMapa:
    """Identidade visual de uma arena: fundo, estilo de paredes e blocos."""

    nome: str
    estilo: str
    imagem_fundo: Path
    cor_fundo_fallback: tuple[int, int, int]


TEMA_PADRAO = TemaMapa(
    nome="Campo Clássico",
    estilo="padrao",
    imagem_fundo=IMAGEM_FUNDO,
    cor_fundo_fallback=(86, 140, 56),
)

TEMAS_MAPA: dict[str, TemaMapa] = {
    "default": TEMA_PADRAO,
    "coliseu": TemaMapa(
        nome="Coliseu",
        estilo="coliseu",
        imagem_fundo=PASTA_FUNDOS / "coliseu.jpg",
        cor_fundo_fallback=(204, 172, 112),
    ),
    "corredores": TemaMapa(
        nome="Avenidas Urbanas",
        estilo="corredores",
        imagem_fundo=PASTA_FUNDOS / "corredores.jpg",
        cor_fundo_fallback=(68, 76, 90),
    ),
    "fortaleza": TemaMapa(
        nome="Base Ártica",
        estilo="fortaleza",
        imagem_fundo=PASTA_FUNDOS / "fortaleza.jpg",
        cor_fundo_fallback=(176, 206, 224),
    ),
    "ruinas": TemaMapa(
        nome="Ruínas da Selva",
        estilo="ruinas",
        imagem_fundo=PASTA_FUNDOS / "ruinas.jpg",
        cor_fundo_fallback=(88, 100, 82),
    ),
    "fabrica": TemaMapa(
        nome="Fábrica Industrial",
        estilo="fabrica",
        imagem_fundo=PASTA_FUNDOS / "fabrica.jpg",
        cor_fundo_fallback=(84, 86, 92),
    ),
}


def obter_tema_mapa(nome_mapa: str) -> TemaMapa:
    """Devolve o tema visual correspondente ao nome do arquivo de mapa.

    Qualquer mapa .png novo sem tema cadastrado usa automaticamente o tema padrão.
    """
    return TEMAS_MAPA.get(nome_mapa.strip().lower(), TEMA_PADRAO)
