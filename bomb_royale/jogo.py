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
    def __init__(self, iniciar_no_menu: bool = False) -> None:
        pygame.init()
        pygame.display.set_caption(TITULO)
        self._tela: pygame.Surface = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
        self._relogio: pygame.time.Clock = pygame.time.Clock()
        self._rodando: bool = True
        self._no_menu: bool = iniciar_no_menu
        self._usou_menu: bool = iniciar_no_menu
        self._opcao_menu: int = 0
        self._pausado: bool = False
        self._opcao_pausa: int = 0
        self._classes_disponiveis: list[str] = list(Jogador.CLASSES)
        self._indice_classe: int = 0
        self._placar: Placar = Placar()
        self._hud: HUD = HUD()
        self._iniciar_partida()

    def _iniciar_partida(self) -> None:
        self._placar.limpar()
        self._pausado = False
        self._opcao_pausa = 0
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
        if self._usou_menu and len(tipos) > len(cantos):
            tipos = [t for t in tipos if t != self._classe_selecionada]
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

    @property
    def _classe_selecionada(self) -> str:
        return self._classes_disponiveis[self._indice_classe]

    def _criar_jogador(self, canto: tuple[int, int]) -> Jogador:
        x, y = Colisor.centro_da_celula(*canto)
        nome_personagem = Jogador.CLASSES[self._classe_selecionada][0]
        return Jogador(x, y, nome=f"{nome_personagem} (Você)", classe=self._classe_selecionada)

    def _criar_inimigo(self, tipo: str, coluna: int, linha: int) -> InimigoBot:
        x, y = Colisor.centro_da_celula(coluna, linha)
        return FabricaInimigos.criar(tipo, x, y)

    def _trocar_classe(self, delta: int) -> None:
        self._indice_classe = (self._indice_classe + delta) % len(self._classes_disponiveis)

    def _confirmar_opcao_menu(self) -> None:
        if self._opcao_menu == 0:
            self._iniciar_partida()
            self._no_menu = False
        else:
            self._rodando = False

    def _confirmar_opcao_pausa(self) -> None:
        if self._opcao_pausa == 0:
            self._pausado = False
        elif self._opcao_pausa == 1:
            self._iniciar_partida()
            self._no_menu = True
            self._opcao_menu = 0
        else:
            self._rodando = False

    def _processar_eventos(self) -> None:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self._rodando = False
            elif self._no_menu:
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        self._rodando = False
                    elif evento.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                        self._opcao_menu = 1 - self._opcao_menu
                    elif evento.key in (pygame.K_LEFT, pygame.K_a):
                        self._trocar_classe(-1)
                    elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                        self._trocar_classe(1)
                    elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self._confirmar_opcao_menu()
                elif evento.type == pygame.MOUSEMOTION:
                    for indice, rect in enumerate(self._hud.obter_botoes_menu()):
                        if rect.collidepoint(evento.pos):
                            self._opcao_menu = indice
                elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    seta_esq, seta_dir = self._hud.obter_setas_classe()
                    if seta_esq.collidepoint(evento.pos):
                        self._trocar_classe(-1)
                    elif seta_dir.collidepoint(evento.pos):
                        self._trocar_classe(1)
                    else:
                        for indice, rect in enumerate(self._hud.obter_botoes_menu()):
                            if rect.collidepoint(evento.pos):
                                self._opcao_menu = indice
                                self._confirmar_opcao_menu()
            elif self._pausado:
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        self._pausado = False
                    elif evento.key in (pygame.K_UP, pygame.K_w):
                        self._opcao_pausa = (self._opcao_pausa - 1) % 3
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        self._opcao_pausa = (self._opcao_pausa + 1) % 3
                    elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self._confirmar_opcao_pausa()
                elif evento.type == pygame.MOUSEMOTION:
                    for indice, rect in enumerate(self._hud.obter_botoes_pausa()):
                        if rect.collidepoint(evento.pos):
                            self._opcao_pausa = indice
                elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    for indice, rect in enumerate(self._hud.obter_botoes_pausa()):
                        if rect.collidepoint(evento.pos):
                            self._opcao_pausa = indice
                            self._confirmar_opcao_pausa()
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    if self._partida_encerrada:
                        self._rodando = False
                    else:
                        self._pausado = True
                        self._opcao_pausa = 0
                elif evento.key == pygame.K_r and self._partida_encerrada:
                    self._iniciar_partida()
                elif evento.key == pygame.K_m and self._partida_encerrada:
                    self._iniciar_partida()
                    self._no_menu = True
                    self._opcao_menu = 0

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
        if self._no_menu or self._pausado or self._partida_encerrada:
            return
        self._fase.atualizar_fase(dt)
        for combatente in self._combatentes:
            self._placar.sincronizar_combatente(combatente)
        self._verificar_fim_de_partida()

    def _desenhar(self) -> None:
        self._fase.desenhar(self._tela)
        if self._no_menu:
            self._hud.desenhar_menu_inicial(
                self._tela, self._opcao_menu, self._classe_selecionada
            )
        else:
            self._hud.desenhar(
                self._tela,
                self._jogador,
                self._placar,
                vivos=len(self._combatentes_ativos()),
            )
            if self._pausado:
                self._hud.desenhar_pausa(self._tela, self._opcao_pausa)
            elif self._partida_encerrada:
                self._hud.desenhar_fim_de_jogo(self._tela, self._mensagem_fim, self._placar)
        pygame.display.flip()

    def loop_principal(self) -> None:
        while self._rodando:
            dt = min(self._relogio.tick(FPS) / 1000, DT_MAXIMO)
            self._processar_eventos()
            self._atualizar(dt)
            self._desenhar()
        pygame.quit()
