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
    TELA_CHEIA,
)
from .fabrica_inimigos import FabricaInimigos
from .fase import Fase
from .hud import HUD
from .jogador import Jogador
from .mapa import Mapa
from .placar import Placar
from .som import GerenciadorSom

if TYPE_CHECKING:
    from .inimigo_bot import InimigoBot


class Jogo:
    DURACAO_CONTAGEM = 1.65

    def __init__(self, iniciar_no_menu: bool = False) -> None:
        pygame.init()
        pygame.display.set_caption(TITULO)
        modo = pygame.FULLSCREEN | pygame.SCALED if TELA_CHEIA else 0
        self._tela: pygame.Surface = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA), modo)
        self._relogio: pygame.time.Clock = pygame.time.Clock()
        self._rodando: bool = True
        self._no_menu: bool = iniciar_no_menu
        self._usou_menu: bool = iniciar_no_menu
        self._opcao_menu: int = 0
        self._pausado: bool = False
        self._opcao_pausa: int = 0
        self._num_jogadores: int = 1
        self._tempo_menu: float = 0.0
        self._contagem_inicio: float = 0.0

        if iniciar_no_menu:
            self._classes_disponiveis: list[str] = list(FabricaInimigos.TIPOS_PRESIDENTES)
        else:
            self._classes_disponiveis = list(Jogador.CLASSES)
        self._indice_classe: int = 0
        self._indice_classe_p2: int = 1 % len(self._classes_disponiveis)

        self._placar: Placar = Placar()
        self._hud: HUD = HUD()
        self._jogadores: list[Jogador] = []
        self._jogador2: Jogador | None = None
        self._iniciar_partida()

    def _iniciar_partida(self) -> None:
        GerenciadorSom.instancia().parar_fala()
        self._placar.limpar()
        self._pausado = False
        self._opcao_pausa = 0
        self._partida_encerrada: bool = False
        self._mensagem_fim: str = ""
        self._contagem_inicio = self.DURACAO_CONTAGEM if self._usou_menu else 0.0
        self._mapa: Mapa = Mapa.sortear()
        self._fase: Fase = Fase(self._mapa)
        cantos = self._mapa.spawns
        if MAX_COMBATENTES > len(cantos):
            raise ValueError(
                f"O mapa '{self._mapa.nome}' tem {len(cantos)} cantos para {MAX_COMBATENTES} combatentes."
            )

        self._jogadores = []
        self._combatentes: list[Combatente] = []
        classes_usadas_humanos: set[str] = set()

        if self._num_jogadores == 2 and self._usou_menu:
            self._jogador = self._criar_jogador(cantos[0], self._classe_selecionada, "p1")
            self._jogador2 = self._criar_jogador(cantos[3], self._classe_selecionada_p2, "p2")
            self._jogadores = [self._jogador, self._jogador2]
            classes_usadas_humanos = {self._classe_selecionada, self._classe_selecionada_p2}
            cantos_bots = [cantos[1], cantos[2]]
        else:
            esquema = "solo"
            self._jogador = self._criar_jogador(cantos[0], self._classe_selecionada, esquema)
            if self._usou_menu:
                self._jogador.tag_jogador = "VOCÊ"
                self._jogador.cor_tag = (92, 224, 255)
            self._jogador2 = None
            self._jogadores = [self._jogador]
            classes_usadas_humanos = {self._classe_selecionada}
            cantos_bots = cantos[1:MAX_COMBATENTES]

        for jog in self._jogadores:
            self._fase.adicionar_entidade(jog)
            self._placar.registrar_combatente(jog.nome)
            self._combatentes.append(jog)

        inimigos = self._criar_inimigos(cantos_bots, classes_usadas_humanos)
        for inimigo in inimigos:
            self._fase.adicionar_entidade(inimigo)
            self._placar.registrar_combatente(inimigo.nome)
            self._combatentes.append(inimigo)

        self._teve_rivais: bool = len(self._combatentes_ativos()) > 1

    def _criar_inimigos(
        self,
        cantos: list[tuple[int, int]],
        excluir: set[str] | None = None,
    ) -> list[InimigoBot]:
        """Sorteia os tipos de bot e os cantos (um bot por canto livre)."""
        excluir = excluir or set()
        if self._usou_menu:
            tipos = [t for t in FabricaInimigos.TIPOS_PRESIDENTES if t not in excluir]
        else:
            tipos = list(FabricaInimigos.TIPOS_CLASSICOS)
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
    def jogador2(self) -> Jogador | None:
        return self._jogador2

    @property
    def jogadores(self) -> list[Jogador]:
        return self._jogadores

    @property
    def num_jogadores(self) -> int:
        return self._num_jogadores

    @property
    def fase(self) -> Fase:
        return self._fase

    @property
    def placar(self) -> Placar:
        return self._placar

    @property
    def _classe_selecionada(self) -> str:
        return self._classes_disponiveis[self._indice_classe]

    @property
    def _classe_selecionada_p2(self) -> str:
        return self._classes_disponiveis[self._indice_classe_p2]

    def _criar_jogador(
        self, canto: tuple[int, int], classe: str, esquema_controles: str
    ) -> Jogador:
        x, y = Colisor.centro_da_celula(*canto)
        if classe in Jogador.PRESIDENTES:
            nome_curto = str(Jogador.PRESIDENTES[classe]["nome_curto"])
        else:
            nome_curto = Jogador.CLASSES[classe][0]
        if esquema_controles == "p1":
            nome = f"{nome_curto} (P1)"
        elif esquema_controles == "p2":
            nome = f"{nome_curto} (P2)"
        else:
            nome = f"{nome_curto} (Você)"
        return Jogador(x, y, nome=nome, classe=classe, esquema_controles=esquema_controles)

    def _criar_inimigo(self, tipo: str, coluna: int, linha: int) -> InimigoBot:
        x, y = Colisor.centro_da_celula(coluna, linha)
        return FabricaInimigos.criar(tipo, x, y)

    def _definir_num_jogadores(self, quantidade: int) -> None:
        quantidade = 2 if quantidade >= 2 else 1
        if self._num_jogadores != quantidade:
            self._num_jogadores = quantidade
            if self._indice_classe_p2 == self._indice_classe:
                self._indice_classe_p2 = (self._indice_classe + 1) % len(self._classes_disponiveis)
            GerenciadorSom.instancia().tocar("menu")

    def _trocar_classe(self, delta: int) -> None:
        total = len(self._classes_disponiveis)
        novo = (self._indice_classe + delta) % total
        if self._num_jogadores == 2 and novo == self._indice_classe_p2 and total > 1:
            novo = (novo + delta) % total
        self._indice_classe = novo
        GerenciadorSom.instancia().tocar("menu")

    def _trocar_classe_p2(self, delta: int) -> None:
        total = len(self._classes_disponiveis)
        novo = (self._indice_classe_p2 + delta) % total
        if novo == self._indice_classe and total > 1:
            novo = (novo + delta) % total
        self._indice_classe_p2 = novo
        GerenciadorSom.instancia().tocar("menu")

    def _selecionar_card_p1(self, indice: int) -> None:
        if self._num_jogadores == 2 and indice == self._indice_classe_p2:
            self._indice_classe, self._indice_classe_p2 = self._indice_classe_p2, self._indice_classe
        else:
            self._indice_classe = indice
        GerenciadorSom.instancia().tocar("menu")

    def _selecionar_card_p2(self, indice: int) -> None:
        if indice == self._indice_classe:
            self._indice_classe, self._indice_classe_p2 = self._indice_classe_p2, self._indice_classe
        else:
            self._indice_classe_p2 = indice
        GerenciadorSom.instancia().tocar("menu")

    def _confirmar_opcao_menu(self) -> None:
        GerenciadorSom.instancia().tocar("menu")
        if self._opcao_menu == 0:
            self._iniciar_partida()
            self._no_menu = False
        else:
            self._rodando = False

    def _confirmar_opcao_pausa(self) -> None:
        GerenciadorSom.instancia().tocar("menu")
        if self._opcao_pausa == 0:
            self._pausado = False
            GerenciadorSom.instancia().retomar_fala()
        elif self._opcao_pausa == 1:
            GerenciadorSom.instancia().alternar_mudo()
        elif self._opcao_pausa == 2:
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
                self._processar_evento_menu(evento)
            elif self._pausado:
                self._processar_evento_pausa(evento)
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    if self._partida_encerrada:
                        self._rodando = False
                    else:
                        self._pausado = True
                        self._opcao_pausa = 0
                        GerenciadorSom.instancia().pausar_fala()
                elif evento.key == pygame.K_r and self._partida_encerrada:
                    self._iniciar_partida()
                elif evento.key == pygame.K_m and self._partida_encerrada:
                    self._iniciar_partida()
                    self._no_menu = True
                    self._opcao_menu = 0
                elif not self._partida_encerrada and self._contagem_inicio <= 0:
                    if evento.key == pygame.K_e and self._jogador.ativo:
                        self._jogador.solicitar_habilidade()
                    elif evento.key == pygame.K_SPACE and self._jogador.ativo:
                        self._jogador.solicitar_disparo()
                    elif (
                        self._jogador2 is not None
                        and self._jogador2.ativo
                        and evento.key in (pygame.K_RSHIFT, pygame.K_RCTRL, pygame.K_KP0)
                    ):
                        self._jogador2.solicitar_habilidade()
                    elif (
                        self._jogador2 is not None
                        and self._jogador2.ativo
                        and evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
                    ):
                        self._jogador2.solicitar_disparo()

    def _processar_evento_menu(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                self._rodando = False
            elif evento.key in (pygame.K_1, pygame.K_KP1):
                self._definir_num_jogadores(1)
            elif evento.key in (pygame.K_2, pygame.K_KP2):
                self._definir_num_jogadores(2)
            elif evento.key == pygame.K_TAB:
                self._definir_num_jogadores(2 if self._num_jogadores == 1 else 1)
            elif evento.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                self._opcao_menu = 1 - self._opcao_menu
                GerenciadorSom.instancia().tocar("menu")
            elif evento.key == pygame.K_a:
                self._trocar_classe(-1)
            elif evento.key == pygame.K_d:
                self._trocar_classe(1)
            elif evento.key == pygame.K_LEFT:
                if self._num_jogadores == 2:
                    self._trocar_classe_p2(-1)
                else:
                    self._trocar_classe(-1)
            elif evento.key == pygame.K_RIGHT:
                if self._num_jogadores == 2:
                    self._trocar_classe_p2(1)
                else:
                    self._trocar_classe(1)
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self._confirmar_opcao_menu()
            elif evento.key == pygame.K_m:
                GerenciadorSom.instancia().alternar_mudo()
        elif evento.type == pygame.MOUSEMOTION:
            for indice, rect in enumerate(self._hud.obter_botoes_menu()):
                if rect.collidepoint(evento.pos):
                    self._opcao_menu = indice
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                if self._hud.obter_botao_som().collidepoint(evento.pos):
                    GerenciadorSom.instancia().alternar_mudo()
                    return
                for modo_idx, rect_modo in enumerate(self._hud.obter_botoes_modo()):
                    if rect_modo.collidepoint(evento.pos):
                        self._definir_num_jogadores(modo_idx + 1)
                        return
                for card_idx, rect_card in enumerate(self._hud.obter_cards_presidentes()):
                    if rect_card.collidepoint(evento.pos):
                        self._selecionar_card_p1(card_idx)
                        return
                for indice, rect in enumerate(self._hud.obter_botoes_menu()):
                    if rect.collidepoint(evento.pos):
                        self._opcao_menu = indice
                        self._confirmar_opcao_menu()
                        return
            elif evento.button == 3 and self._num_jogadores == 2:
                for card_idx, rect_card in enumerate(self._hud.obter_cards_presidentes()):
                    if rect_card.collidepoint(evento.pos):
                        self._selecionar_card_p2(card_idx)
                        return

    def _processar_evento_pausa(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                self._pausado = False
                GerenciadorSom.instancia().retomar_fala()
            elif evento.key in (pygame.K_UP, pygame.K_w):
                self._opcao_pausa = (self._opcao_pausa - 1) % 4
                GerenciadorSom.instancia().tocar("menu")
            elif evento.key in (pygame.K_DOWN, pygame.K_s):
                self._opcao_pausa = (self._opcao_pausa + 1) % 4
                GerenciadorSom.instancia().tocar("menu")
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

    def _combatentes_ativos(self) -> list[Combatente]:
        return [e for e in self._fase.entidades if isinstance(e, Combatente) and e.ativo]

    def _verificar_fim_de_partida(self) -> None:
        ativos = self._combatentes_ativos()
        if self._num_jogadores == 2 and self._jogador2 is not None:
            humanos_vivos = [j for j in self._jogadores if j.ativo]
            if len(ativos) == 0:
                self._partida_encerrada = True
                self._mensagem_fim = "EMPATE EXPLOSIVO!"
                GerenciadorSom.instancia().tocar("derrota")
            elif self._teve_rivais and len(ativos) == 1:
                vencedor = ativos[0]
                self._partida_encerrada = True
                if vencedor is self._jogador:
                    nome_curto = self._jogador.nome.split(" (")[0].upper()
                    self._mensagem_fim = f"VITÓRIA P1 ({nome_curto})!"
                    GerenciadorSom.instancia().tocar("vitoria")
                elif vencedor is self._jogador2:
                    nome_curto = self._jogador2.nome.split(" (")[0].upper()
                    self._mensagem_fim = f"VITÓRIA P2 ({nome_curto})!"
                    GerenciadorSom.instancia().tocar("vitoria")
                else:
                    self._mensagem_fim = f"{vencedor.nome.upper()} VENCEU!"
                    GerenciadorSom.instancia().tocar("derrota")
                GerenciadorSom.instancia().tocar_fala(vencedor.id_presidente, "vitoria", forcar=True)
            elif not humanos_vivos:
                self._partida_encerrada = True
                self._mensagem_fim = "GAME OVER — BOTS VENCERAM!"
                GerenciadorSom.instancia().tocar("derrota")
            return

        if not self._jogador.ativo:
            self._partida_encerrada = True
            self._mensagem_fim = "GAME OVER"
            GerenciadorSom.instancia().tocar("derrota")
        elif self._teve_rivais and len(ativos) == 1 and ativos[0] is self._jogador:
            self._partida_encerrada = True
            self._mensagem_fim = "VITÓRIA ROYALE!"
            GerenciadorSom.instancia().tocar("vitoria")
            GerenciadorSom.instancia().tocar_fala(
                self._jogador.id_presidente, "vitoria", forcar=True
            )

    def _atualizar(self, dt: float) -> None:
        if self._no_menu:
            self._tempo_menu += dt
            return
        if self._pausado or self._partida_encerrada:
            return
        if self._contagem_inicio > 0:
            self._contagem_inicio = max(0.0, self._contagem_inicio - dt)
            return
        self._fase.atualizar_fase(dt)
        for combatente in self._combatentes:
            self._placar.sincronizar_combatente(combatente)
        self._verificar_fim_de_partida()

    def _desenhar(self) -> None:
        self._fase.desenhar(self._tela)
        if self._no_menu:
            self._hud.desenhar_menu_inicial(
                self._tela,
                opcao_selecionada=self._opcao_menu,
                classe_selecionada=self._classe_selecionada,
                num_jogadores=self._num_jogadores,
                classe_selecionada_p2=self._classe_selecionada_p2,
                tempo_anim=self._tempo_menu,
                som_mutado=GerenciadorSom.instancia().mutado,
            )
        else:
            vivos = len(self._combatentes_ativos())
            if self._num_jogadores == 2 and self._jogador2 is not None:
                self._hud.desenhar_coop(
                    self._tela, self._jogador, self._jogador2, self._placar, vivos=vivos
                )
            else:
                self._hud.desenhar(
                    self._tela, self._jogador, self._placar, vivos=vivos
                )
            if self._contagem_inicio > 0 and not self._pausado:
                self._hud.desenhar_contagem_inicial(self._tela, self._contagem_inicio)
            if self._pausado:
                self._hud.desenhar_pausa(
                    self._tela, self._opcao_pausa, som_mutado=GerenciadorSom.instancia().mutado
                )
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
