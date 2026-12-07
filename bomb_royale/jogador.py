from __future__ import annotations

from pathlib import Path
from typing import ClassVar, TYPE_CHECKING

import pygame

from .bloco import Bloco
from .bomba import Bomba
from .colisor import Colisor
from .combatente import Combatente
from .configuracoes import (
    COOLDOWN_HABILIDADE_BUILDER,
    COOLDOWN_HABILIDADE_JUMPER,
    COOLDOWN_HABILIDADE_KICKER,
    MAX_BLOCOS_BUILDER,
    SPRITE_BOT_ANGEL,
    SPRITE_BOT_BUILDER,
    SPRITE_BOT_JUMPER,
    SPRITE_BOT_SMOKER,
    SPRITE_JOGADOR,
    TAMANHO_CELULA,
    VELOCIDADE_JOGADOR,
)
from .fumaca import Fumaca

if TYPE_CHECKING:
    from .fase import Fase


class Jogador(Combatente):
    COOLDOWN_SMOKER: ClassVar[float] = 60.0
    COOLDOWN_ANGEL: ClassVar[float] = 30.0
    DURACAO_BOOST_ANGEL: ClassVar[float] = 5.0
    MULTIPLICADOR_BOOST_ANGEL: ClassVar[float] = 1.5

    # chave -> (nome exibido, caminho do sprite, descrição curta da habilidade)
    CLASSES: ClassVar[dict[str, tuple[str, Path, str]]] = {
        "kicker": ("Gabriel", SPRITE_JOGADOR, "Chuta bombas em linha reta (60s)"),
        "builder": ("Matheus", SPRITE_BOT_BUILDER, "Cria blocos destrutíveis (3s)"),
        "jumper": ("Gustavo", SPRITE_BOT_JUMPER, "Pula 1 obstáculo à frente (15s)"),
        "smoker": ("Lucas", SPRITE_BOT_SMOKER, "Solta cortina de fumaça 3x3 (60s)"),
        "angel": ("Antônio", SPRITE_BOT_ANGEL, "+1 vida (>2) ou Boost 1x1 (30s)"),
    }

    def __init__(
        self, x: float, y: float, nome: str = "Jogador", classe: str = "kicker"
    ) -> None:
        if classe not in self.CLASSES:
            raise ValueError(f"Classe de jogador desconhecida: {classe}")
        _, sprite, _ = self.CLASSES[classe]
        super().__init__(nome, x, y, VELOCIDADE_JOGADOR, sprite)
        self._classe: str = classe
        self._direcao_x: int = 0
        self._direcao_y: int = 0
        self._tempo_recarga_habilidade: float = 0.0
        self._blocos_criados: list[Bloco] = []
        self._vida_extra_usada: bool = False
        self._tempo_boost_velocidade: float = 0.0

    @property
    def classe(self) -> str:
        return self._classe

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    def processar_input(self, fase: Fase) -> None:
        teclas = pygame.key.get_pressed()
        self._direcao_x = 0
        self._direcao_y = 0

        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            self._direcao_x = -1

        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            self._direcao_x = 1

        if teclas[pygame.K_w] or teclas[pygame.K_UP]:
            self._direcao_y = -1

        if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
            self._direcao_y = 1

        if teclas[pygame.K_SPACE]:
            self.arma.disparar(self, fase)

        if teclas[pygame.K_e]:
            self.usar_habilidade(fase)

    def _habilidade_kicker(self, fase: Fase) -> None:
        direcao_x, direcao_y = self.direcao_olhando
        coluna, linha = self.celula
        alvo = (coluna + direcao_x, linha + direcao_y)
        for bomba in fase.bombas:
            if bomba.celula == alvo and not bomba.deslizando:
                bomba.chutar(direcao_x, direcao_y)
                self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_KICKER
                return

    def _habilidade_builder(self, fase: Fase) -> None:
        self._blocos_criados = [b for b in self._blocos_criados if b.ativo]
        if len(self._blocos_criados) >= MAX_BLOCOS_BUILDER:
            return
        dx, dy = self.direcao_olhando
        coluna, linha = self.celula
        alvo_c, alvo_l = coluna + dx, linha + dy
        if (alvo_c, alvo_l) in fase.celulas_bloqueadas() or fase.mapa.eh_parede(alvo_c, alvo_l):
            return
        if fase.obter_entidades(alvo_c, alvo_l):
            return
        bloco = Bloco(alvo_c * TAMANHO_CELULA, alvo_l * TAMANHO_CELULA, destrutivel=True)
        if any(
            Colisor.verificar(bloco, e)
            for e in fase.entidades
            if isinstance(e, Combatente) and e.ativo
        ):
            return
        fase.adicionar_entidade(bloco)
        self._blocos_criados.append(bloco)
        self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_BUILDER

    def _tem_obstaculo_em(self, fase: Fase, coluna: int, linha: int) -> bool:
        return any(
            isinstance(e, (Bloco, Bomba)) for e in fase.obter_entidades(coluna, linha)
        )

    def _habilidade_jumper(self, fase: Fase) -> None:
        dx, dy = self.direcao_olhando
        coluna, linha = self.celula
        vizinha = (coluna + dx, linha + dy)
        destino = (coluna + 2 * dx, linha + 2 * dy)
        if (
            self._tem_obstaculo_em(fase, *vizinha)
            and not self._tem_obstaculo_em(fase, *destino)
            and not fase.mapa.eh_parede(*destino)
        ):
            self.x, self.y = Colisor.centro_da_celula(*destino)
            self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_JUMPER

    def _habilidade_smoker(self, fase: Fase) -> None:
        coluna, linha = self.celula
        fase.adicionar_entidade(Fumaca(coluna, linha))
        self._tempo_recarga_habilidade = self.COOLDOWN_SMOKER

    def _habilidade_angel(self, fase: Fase) -> None:
        vivos = sum(
            1 for e in fase.entidades if isinstance(e, Combatente) and e.ativo
        )
        if vivos > 2 and not self._vida_extra_usada:
            self.vida += 1
            self._vida_extra_usada = True
            self._tempo_recarga_habilidade = self.COOLDOWN_ANGEL
        elif vivos == 2:
            self._tempo_boost_velocidade = self.DURACAO_BOOST_ANGEL
            self._tempo_recarga_habilidade = self.COOLDOWN_ANGEL

    def usar_habilidade(self, fase: Fase) -> None:
        """Executa a habilidade especial da classe escolhida pelo jogador."""
        if not self.habilidade_pronta:
            return
        if self._classe == "kicker":
            self._habilidade_kicker(fase)
        elif self._classe == "builder":
            self._habilidade_builder(fase)
        elif self._classe == "jumper":
            self._habilidade_jumper(fase)
        elif self._classe == "smoker":
            self._habilidade_smoker(fase)
        elif self._classe == "angel":
            self._habilidade_angel(fase)

    def mover(self, direcao_x: float, direcao_y: float, dt: float, fase: Fase) -> bool:
        if self._tempo_boost_velocidade > 0:
            return super().mover(
                direcao_x, direcao_y, dt * self.MULTIPLICADOR_BOOST_ANGEL, fase
            )
        return super().mover(direcao_x, direcao_y, dt, fase)

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)
        self._tempo_boost_velocidade = max(0.0, self._tempo_boost_velocidade - dt)
        self.processar_input(fase)
        self._atualizar_arma(dt)
        self.mover(self._direcao_x, self._direcao_y, dt, fase)
        self._atualizar_animacao(dt)
