from __future__ import annotations

import math
from typing import TYPE_CHECKING

from .bloco import Bloco
from .bomba import Bomba
from .canhao_pickup import CanhaoPickup
from .colisor import Colisor
from .configuracoes import (
    ALCANCE_ROUBO_LULA,
    DANO_MISSIL_PUTIN,
    DURACAO_MODO_JACARE,
    MIN_CELULAS_LIVRES_BUILDER,
    TAMANHO_CELULA,
)
from .navegacao import Navegacao
from .rastro_missil import RastroMissil
from .som import GerenciadorSom

if TYPE_CHECKING:
    from .combatente import Combatente
    from .fase import Fase


NOMES_PODERES: dict[str, str] = {
    "trump": "MURO",
    "putin": "MÍSSIL",
    "lula": "ROUBAR",
    "bolsonaro": "JACARÉ",
}

CORES_PODERES: dict[str, tuple[int, int, int]] = {
    "trump": (132, 196, 255),
    "putin": (255, 108, 86),
    "lula": (255, 214, 66),
    "bolsonaro": (106, 232, 122),
}


def executar_muro_trump(
    combatente: Combatente,
    fase: Fase,
    blocos_criados: list[Bloco],
    checar_auto_prisao: bool = False,
    max_muros: int | None = None,
) -> bool:
    """Ergue 1 muro do Trump na célula à frente sempre que o espaço estiver vago.

    O muro bloqueia passagem e barra o Míssil da Rússia (quebrando ao ser atingido
    por bomba ou míssil). Se o próprio combatente estiver encostado na borda da
    célula à frente, ele é empurrado suavemente para dentro da sua célula.
    """
    from .combatente import Combatente as ClasseCombatente

    blocos_criados[:] = [b for b in blocos_criados if b.ativo]
    if max_muros is not None and len(blocos_criados) >= max_muros:
        return False

    dx, dy = combatente.direcao_olhando
    coluna, linha = combatente.celula
    alvo_c, alvo_l = coluna + dx, linha + dy

    if (alvo_c, alvo_l) in fase.celulas_bloqueadas() or fase.mapa.eh_parede(alvo_c, alvo_l):
        return False

    # Não construir em cima de pickup do canhão
    for entidade in fase.obter_entidades(alvo_c, alvo_l):
        if entidade.ativo and isinstance(entidade, CanhaoPickup):
            return False

    if checar_auto_prisao:
        livres = Navegacao.contar_alcancaveis(
            combatente.celula,
            fase.celulas_bloqueadas() | {(alvo_c, alvo_l)},
            MIN_CELULAS_LIVRES_BUILDER,
        )
        if livres < MIN_CELULAS_LIVRES_BUILDER:
            return False

    muro = Bloco(
        alvo_c * TAMANHO_CELULA,
        alvo_l * TAMANHO_CELULA,
        destrutivel=True,
        estilo="muro_trump",
    )

    # Só bloqueia se OUTRO combatente estiver ocupando/encostando na célula do muro
    for e in fase.entidades:
        if isinstance(e, ClasseCombatente) and e.ativo and e is not combatente:
            if e.celula == (alvo_c, alvo_l) or Colisor.verificar(muro, e):
                return False

    # Se o próprio construtor estava na beirada da célula andando para frente,
    # ajusta suavemente para fora do novo muro sem impedir a construção.
    if Colisor.verificar(muro, combatente):
        meia_l = combatente.largura / 2
        meia_a = combatente.altura / 2
        rect_muro = muro.retangulo
        if dx > 0:
            combatente.x = min(combatente.x, rect_muro.left - meia_l - 1)
        elif dx < 0:
            combatente.x = max(combatente.x, rect_muro.right + meia_l + 1)
        elif dy > 0:
            combatente.y = min(combatente.y, rect_muro.top - meia_a - 1)
        elif dy < 0:
            combatente.y = max(combatente.y, rect_muro.bottom + meia_a + 1)

    fase.adicionar_entidade(muro)
    blocos_criados.append(muro)
    GerenciadorSom.instancia().tocar("muro")
    GerenciadorSom.instancia().tocar_fala(combatente.id_presidente, "habilidade")
    cx, cy = Colisor.centro_da_celula(alvo_c, alvo_l)
    fase.adicionar_texto_flutuante("MURO!", cx, cy - 12, CORES_PODERES["trump"])
    return True


def executar_missil_putin(combatente: Combatente, fase: Fase) -> bool:
    """Dispara o Míssil da Rússia em linha reta.

    - Não atravessa paredes nem blocos destrutíveis.
    - O Muro do Trump bloqueia o míssil (impedindo de atingir quem está atrás),
      e é quebrado no impacto (assim como por bombas).
    - Causa dano pesado em combatentes e detona bombas no trajeto.
    """
    from .combatente import Combatente as ClasseCombatente

    dx, dy = combatente.direcao_olhando
    coluna, linha = combatente.celula
    celulas_atingidas: list[tuple[int, int]] = []
    bloqueado_por_muro = False
    celula_bloqueio: tuple[int, int] | None = None
    eliminou_rival = False

    while True:
        coluna += dx
        linha += dy
        if fase.mapa.eh_parede(coluna, linha):
            break

        entidades_celula = [
            e for e in fase.obter_entidades(coluna, linha) if e.ativo and e is not combatente
        ]
        # Muro do Trump barra o míssil (protege quem está atrás) e quebra no impacto
        muros_trump = [e for e in entidades_celula if isinstance(e, Bloco) and e.eh_muro_trump]
        if muros_trump:
            for muro in muros_trump:
                muro.receber_dano(1)
            combatente.pontuacao += 10
            bloqueado_por_muro = True
            celula_bloqueio = (coluna, linha)
            bx, by = Colisor.centro_da_celula(coluna, linha)
            fase.adicionar_texto_flutuante("MURO BARROU!", bx, by - 14, (120, 220, 255))
            GerenciadorSom.instancia().tocar("bloqueado")
            break

        celulas_atingidas.append((coluna, linha))
        parar = False
        for entidade in entidades_celula:
            if isinstance(entidade, Bloco) and entidade.destrutivel:
                entidade.receber_dano(1)
                combatente.pontuacao += 10
                parar = True
            elif isinstance(entidade, Bomba):
                entidade.receber_dano(1)
            elif isinstance(entidade, ClasseCombatente):
                entidade.receber_dano(DANO_MISSIL_PUTIN)
                combatente.pontuacao += 80
                if not entidade.ativo:
                    combatente.pontuacao += 100
                    eliminou_rival = True
                fase.adicionar_texto_flutuante(
                    f"-{DANO_MISSIL_PUTIN}!",
                    entidade.x,
                    entidade.y - 26,
                    (255, 88, 72),
                )
        if parar:
            break

    if not celulas_atingidas and not bloqueado_por_muro:
        return False

    fase.adicionar_entidade(
        RastroMissil(
            celulas_atingidas,
            (dx, dy),
            bloqueado_por_muro=bloqueado_por_muro,
            celula_bloqueio=celula_bloqueio,
        )
    )
    fase.tremer(6.0, 0.22)
    GerenciadorSom.instancia().tocar("missil")
    GerenciadorSom.instancia().tocar_fala(
        combatente.id_presidente,
        "vitoria" if eliminou_rival else "habilidade",
    )
    fase.adicionar_texto_flutuante("MÍSSIL!", combatente.x, combatente.y - 30, CORES_PODERES["putin"])
    return True


def executar_modo_jacare(combatente: Combatente, fase: Fase) -> bool:
    """Transforma o combatente em Jacaré com boost de velocidade e mordida ao encostar."""
    combatente.ativar_modo_jacare(DURACAO_MODO_JACARE)
    GerenciadorSom.instancia().tocar("jacare")
    GerenciadorSom.instancia().tocar_fala(combatente.id_presidente, "habilidade")
    fase.adicionar_texto_flutuante(
        "MODO JACARÉ!", combatente.x, combatente.y - 32, CORES_PODERES["bolsonaro"]
    )
    return True


def encontrar_alvo_roubo(
    combatente: Combatente, fase: Fase, alcance: float = ALCANCE_ROUBO_LULA
) -> tuple[Combatente, str] | None:
    """Encontra o combatente vivo mais próximo com habilidade copiável dentro do alcance."""
    from .combatente import Combatente as ClasseCombatente

    col_orig, lin_orig = combatente.celula
    melhor: tuple[float, Combatente, str] | None = None
    for entidade in fase.entidades:
        if not isinstance(entidade, ClasseCombatente) or not entidade.ativo or entidade is combatente:
            continue
        poder = entidade.poder_roubavel
        if poder not in ("trump", "putin", "bolsonaro"):
            continue
        col_alvo, lin_alvo = entidade.celula
        dist = math.hypot(col_alvo - col_orig, lin_alvo - lin_orig)
        if dist <= alcance and (melhor is None or dist < melhor[0]):
            melhor = (dist, entidade, poder)
    if melhor is None:
        return None
    return melhor[1], melhor[2]


def executar_poder_por_tipo(
    tipo: str,
    combatente: Combatente,
    fase: Fase,
    blocos_criados: list[Bloco],
    checar_auto_prisao: bool = False,
    max_muros: int | None = None,
) -> bool:
    if tipo == "trump":
        return executar_muro_trump(
            combatente,
            fase,
            blocos_criados,
            checar_auto_prisao=checar_auto_prisao,
            max_muros=max_muros,
        )
    if tipo == "putin":
        return executar_missil_putin(combatente, fase)
    if tipo == "bolsonaro":
        return executar_modo_jacare(combatente, fase)
    return False
