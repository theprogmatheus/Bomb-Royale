from __future__ import annotations

import random
from typing import TYPE_CHECKING

import pygame

from .colisor import Colisor
from .combatente import Combatente
from .configuracoes import (
    ALTURA_TELA,
    DT_MAXIMO,
    FPS,
    LARGURA_TELA,
    MAX_COMBATENTES,
    TITULO,
)
from .fabrica_inimigos import FabricaInimigos
from .fase import Fase
from .hud import HUD
from .jogador import Jogador
from .mapa import Mapa
from .placar import Placar

if TYPE_CHECKING:
    from .inimigo_bot import InimigoBot


class Jogo:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(TITULO)
        self._tela: pygame.Surface = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
        self._relogio: pygame.time.Clock = pygame.time.Clock()
        self._rodando: bool = True
        self._placar: Placar = Placar()
        self._hud: HUD = HUD()
        self._iniciar_partida()

    def _iniciar_partida(self) -> None:
        self._placar.limpar()
        self._partida_encerrada: bool = False
        self._mensagem_fim: str = ""
        self._mapa: Mapa = Mapa.sortear()
        self._fase: Fase = Fase(self._mapa)
        cantos = self._mapa.spawns
        if MAX_COMBATENTES > len(cantos):
            raise ValueError(
                f"O mapa '{self._mapa.nome}' tem {len(cantos)} cantos para {MAX_COMBATENTES} combatentes."
            )
        self._jogador: Jogador = self._criar_jogador(cantos[0])
        self._fase.adicionar_entidade(self._jogador)
        self._placar.registrar_combatente(self._jogador.nome)
        self._combatentes: list[Combatente] = [self._jogador]
        inimigos = self._criar_inimigos(cantos[1:MAX_COMBATENTES])
        for inimigo in inimigos:
            self._fase.adicionar_entidade(inimigo)
            self._placar.registrar_combatente(inimigo.nome)
            self._combatentes.append(inimigo)
        self._teve_rivais: bool = len(self._combatentes_ativos()) > 1

    def _criar_inimigos(self, cantos: list[tuple[int, int]]) -> list[InimigoBot]:
        """Sorteia os tipos de bot e os cantos (um bot por canto livre)."""
        tipos = list(FabricaInimigos.TIPOS)
        tipos = random.sample(tipos, min(len(tipos), len(cantos)))
        cantos = random.sample(cantos, len(tipos))
        return [
            self._criar_inimigo(tipo, coluna, linha)
            for tipo, (coluna, linha) in zip(tipos, cantos)
        ]

    @property
    def jogador(self) -> Jogador:
        return self._jogador

    @property
    def fase(self) -> Fase:
        return self._fase

    @property
    def placar(self) -> Placar:
        return self._placar

    def _criar_jogador(self, canto: tuple[int, int]) -> Jogador:
        x, y = Colisor.centro_da_celula(*canto)
        return Jogador(x, y)

    def _criar_inimigo(self, tipo: str, coluna: int, linha: int) -> InimigoBot:
        x, y = Colisor.centro_da_celula(coluna, linha)
        return FabricaInimigos.criar(tipo, x, y)

    def _processar_eventos(self) -> None:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self._rodando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self._rodando = False
                elif evento.key == pygame.K_r and self._partida_encerrada:
                    self._iniciar_partida()

    def _combatentes_ativos(self) -> list[Combatente]:
        return [e for e in self._fase.entidades if isinstance(e, Combatente) and e.ativo]

    def _verificar_fim_de_partida(self) -> None:
        ativos = self._combatentes_ativos()
        if not self._jogador.ativo:
            self._partida_encerrada = True
            self._mensagem_fim = "GAME OVER"
        elif self._teve_rivais and len(ativos) == 1 and ativos[0] is self._jogador:
            self._partida_encerrada = True
            self._mensagem_fim = "VITÓRIA ROYALE!"

    def _atualizar(self, dt: float) -> None:
        if self._partida_encerrada:
            return
        self._fase.atualizar_fase(dt)
        for combatente in self._combatentes:
            self._placar.sincronizar_combatente(combatente)
        self._verificar_fim_de_partida()

    def _desenhar(self) -> None:
        self._fase.desenhar(self._tela)
        self._hud.desenhar(
            self._tela,
            self._jogador,
            self._placar,
            vivos=len(self._combatentes_ativos()),
        )
        if self._partida_encerrada:
            self._hud.desenhar_fim_de_jogo(self._tela, self._mensagem_fim, self._placar)
        pygame.display.flip()

    def loop_principal(self) -> None:
        while self._rodando:
            dt = min(self._relogio.tick(FPS) / 1000, DT_MAXIMO)
            self._processar_eventos()
            self._atualizar(dt)
            self._desenhar()
        pygame.quit()
