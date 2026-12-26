from __future__ import annotations

from pathlib import Path
from typing import ClassVar, TYPE_CHECKING

import pygame

from .bloco import Bloco
from .bomba import Bomba
from .colisor import Colisor
from .combatente import Combatente
from .configuracoes import (
    COOLDOWN_HABILIDADE_BOLSONARO,
    COOLDOWN_HABILIDADE_BUILDER,
    COOLDOWN_HABILIDADE_JUMPER,
    COOLDOWN_HABILIDADE_KICKER,
    COOLDOWN_HABILIDADE_LULA,
    COOLDOWN_HABILIDADE_PUTIN,
    COOLDOWN_HABILIDADE_TRUMP,
    MAX_BLOCOS_BUILDER,
    PORTRAIT_BOLSONARO,
    PORTRAIT_LULA,
    PORTRAIT_PUTIN,
    PORTRAIT_TRUMP,
    SPRITE_BOLSONARO,
    SPRITE_BOT_ANGEL,
    SPRITE_BOT_BUILDER,
    SPRITE_BOT_JUMPER,
    SPRITE_BOT_SMOKER,
    SPRITE_JOGADOR,
    SPRITE_LULA,
    SPRITE_PUTIN,
    SPRITE_TRUMP,
    TAMANHO_CELULA,
    VELOCIDADE_JOGADOR,
)
from .fumaca import Fumaca
from .poderes import (
    CORES_PODERES,
    NOMES_PODERES,
    encontrar_alvo_roubo,
    executar_missil_putin,
    executar_modo_jacare,
    executar_muro_trump,
    executar_poder_por_tipo,
)
from .som import GerenciadorSom

if TYPE_CHECKING:
    from .fase import Fase


class Jogador(Combatente):
    COOLDOWN_SMOKER: ClassVar[float] = 60.0
    COOLDOWN_ANGEL: ClassVar[float] = 30.0
    DURACAO_BOOST_ANGEL: ClassVar[float] = 5.0
    MULTIPLICADOR_BOOST_ANGEL: ClassVar[float] = 1.5

    # Metadados completos dos 4 Presidentes jogáveis
    PRESIDENTES: ClassVar[dict[str, dict[str, object]]] = {
        "trump": {
            "nome": "Donald Trump",
            "nome_curto": "Trump",
            "pais": "EUA",
            "sprite": SPRITE_TRUMP,
            "retrato": PORTRAIT_TRUMP,
            "poder": "MURO",
            "cooldown_txt": "8s",
            "cor": (132, 196, 255),
            "descricao": "Sobe muro na frente (bloqueia Míssil da Rússia) • CD 8s",
        },
        "putin": {
            "nome": "Vladimir Putin",
            "nome_curto": "Putin",
            "pais": "RU",
            "sprite": SPRITE_PUTIN,
            "retrato": PORTRAIT_PUTIN,
            "poder": "MÍSSIL",
            "cooldown_txt": "20s",
            "cor": (255, 108, 86),
            "descricao": "Míssil em linha reta (-2 vidas; muro do Trump barra) • CD 20s",
        },
        "lula": {
            "nome": "Lula",
            "nome_curto": "Lula",
            "pais": "BR",
            "sprite": SPRITE_LULA,
            "retrato": PORTRAIT_LULA,
            "poder": "ROUBAR",
            "cooldown_txt": "12s",
            "cor": (255, 214, 66),
            "descricao": "Rouba 1 uso do poder do rival mais próximo (sem tirar dele) • CD 12s",
        },
        "bolsonaro": {
            "nome": "Jair Bolsonaro",
            "nome_curto": "Bolsonaro",
            "pais": "BR",
            "sprite": SPRITE_BOLSONARO,
            "retrato": PORTRAIT_BOLSONARO,
            "poder": "JACARÉ",
            "cooldown_txt": "18s",
            "cor": (106, 232, 122),
            "descricao": "Vira Jacaré por 5s (+vel, encostar tira 1 vida) • CD 18s",
        },
    }

    # chave -> (nome exibido, caminho do sprite, descrição curta da habilidade)
    # Mantém classes clássicas (kicker primeiro) para compatibilidade com testes unitários.
    CLASSES: ClassVar[dict[str, tuple[str, Path, str]]] = {
        "kicker": ("Kicker", SPRITE_JOGADOR, "Chuta bombas em linha reta (60s)"),
        "builder": ("Builder", SPRITE_BOT_BUILDER, "Cria blocos destrutíveis (3s)"),
        "jumper": ("Jumper", SPRITE_BOT_JUMPER, "Pula 1 obstáculo à frente (15s)"),
        "smoker": ("Smoker", SPRITE_BOT_SMOKER, "Solta cortina de fumaça 3x3 (60s)"),
        "angel": ("Angel", SPRITE_BOT_ANGEL, "+1 vida (>2) ou Boost 1x1 (30s)"),
        "trump": (
            "Donald Trump",
            SPRITE_TRUMP,
            "Sobe muro na frente (bloqueia Míssil da Rússia) • CD 8s",
        ),
        "putin": (
            "Vladimir Putin",
            SPRITE_PUTIN,
            "Míssil em linha reta (-2 vidas; muro do Trump barra) • CD 20s",
        ),
        "lula": (
            "Lula",
            SPRITE_LULA,
            "Rouba 1 uso do poder do rival mais próximo • CD 12s",
        ),
        "bolsonaro": (
            "Jair Bolsonaro",
            SPRITE_BOLSONARO,
            "Vira Jacaré por 5s (+vel, encostar tira 1 vida) • CD 18s",
        ),
    }

    def __init__(
        self,
        x: float,
        y: float,
        nome: str = "Jogador",
        classe: str = "kicker",
        esquema_controles: str = "solo",
    ) -> None:
        if classe not in self.CLASSES:
            raise ValueError(f"Classe de jogador desconhecida: {classe}")
        _, sprite, _ = self.CLASSES[classe]
        pais = str(self.PRESIDENTES[classe]["pais"]) if classe in self.PRESIDENTES else ""
        id_pres = classe if classe in self.PRESIDENTES else None
        super().__init__(nome, x, y, VELOCIDADE_JOGADOR, sprite, pais=pais, id_presidente=id_pres)
        self._classe: str = classe
        self._esquema_controles: str = esquema_controles
        if esquema_controles == "p1":
            self.tag_jogador = "P1"
            self.cor_tag = (92, 224, 255)
        elif esquema_controles == "p2":
            self.tag_jogador = "P2"
            self.cor_tag = (255, 118, 86)

        self._direcao_x: int = 0
        self._direcao_y: int = 0
        self._tempo_recarga_habilidade: float = 0.0
        self._blocos_criados: list[Bloco] = []
        self._vida_extra_usada: bool = False
        self._tempo_boost_velocidade: float = 0.0
        self._habilidade_roubada: str | None = None
        self._alvo_roubo_atual: str | None = None
        self._aviso_habilidade_cd: float = 0.0
        self._hab_estava_pressionada: bool = False
        self._habilidade_solicitada: bool = False
        self._disparo_solicitado: bool = False

    def solicitar_habilidade(self) -> None:
        """Registra aperto de tecla de habilidade vindo de evento KEYDOWN (não perde toques rápidos)."""
        self._habilidade_solicitada = True

    def solicitar_disparo(self) -> None:
        """Registra aperto de tecla de bomba/canhão vindo de evento KEYDOWN."""
        self._disparo_solicitado = True

    @property
    def classe(self) -> str:
        return self._classe

    @property
    def esquema_controles(self) -> str:
        return self._esquema_controles

    @property
    def rotulo_tecla_habilidade(self) -> str:
        return "RSH" if self._esquema_controles == "p2" else "E"

    @property
    def tempo_recarga_habilidade(self) -> float:
        return self._tempo_recarga_habilidade

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    @property
    def habilidade_roubada(self) -> str | None:
        return self._habilidade_roubada

    @property
    def alvo_roubo_atual(self) -> str | None:
        return self._alvo_roubo_atual

    @property
    def poder_roubavel(self) -> str | None:
        if self._classe in ("trump", "putin", "bolsonaro"):
            return self._classe
        if self._classe == "lula":
            return self._habilidade_roubada
        return None

    def processar_input(self, fase: Fase) -> None:
        teclas = pygame.key.get_pressed()
        self._direcao_x = 0
        self._direcao_y = 0

        if self._esquema_controles == "p1":
            if teclas[pygame.K_a]:
                self._direcao_x = -1
            if teclas[pygame.K_d]:
                self._direcao_x = 1
            if teclas[pygame.K_w]:
                self._direcao_y = -1
            if teclas[pygame.K_s]:
                self._direcao_y = 1
            disparou = teclas[pygame.K_SPACE]
            pressionando_hab = teclas[pygame.K_e]
        elif self._esquema_controles == "p2":
            if teclas[pygame.K_LEFT]:
                self._direcao_x = -1
            if teclas[pygame.K_RIGHT]:
                self._direcao_x = 1
            if teclas[pygame.K_UP]:
                self._direcao_y = -1
            if teclas[pygame.K_DOWN]:
                self._direcao_y = 1
            disparou = teclas[pygame.K_RETURN] or teclas[pygame.K_KP_ENTER]
            pressionando_hab = (
                teclas[pygame.K_RSHIFT] or teclas[pygame.K_RCTRL] or teclas[pygame.K_KP0]
            )
        else:
            if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
                self._direcao_x = -1
            if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
                self._direcao_x = 1
            if teclas[pygame.K_w] or teclas[pygame.K_UP]:
                self._direcao_y = -1
            if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
                self._direcao_y = 1
            disparou = teclas[pygame.K_SPACE]
            pressionando_hab = teclas[pygame.K_e]

        # Atualiza imediatamente a direção visual antes de atirar/usar poder,
        # para que virar + apertar E/Espaço no mesmo frame mire na direção nova.
        self._atualizar_direcao_visual(self._direcao_x, self._direcao_y)

        if disparou or self._disparo_solicitado:
            self._disparo_solicitado = False
            self.arma.disparar(self, fase)

        acionar_hab = self._habilidade_solicitada or (
            pressionando_hab and not self._hab_estava_pressionada
        )
        self._habilidade_solicitada = False
        if acionar_hab:
            self.usar_habilidade(fase)
        self._hab_estava_pressionada = bool(pressionando_hab)

    # --- habilidades dos 4 presidentes -----------------------------------

    def _mostrar_aviso_habilidade(self, fase: Fase, texto: str) -> None:
        if self._aviso_habilidade_cd <= 0:
            fase.adicionar_texto_flutuante(
                texto, self.x, self.y - 30, (255, 196, 92), duracao=0.85
            )
            GerenciadorSom.instancia().tocar("bloqueado")
            self._aviso_habilidade_cd = 0.55

    def _habilidade_trump(self, fase: Fase) -> None:
        if executar_muro_trump(self, fase, self._blocos_criados, max_muros=None):
            self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_TRUMP
        else:
            self._mostrar_aviso_habilidade(fase, "SEM ESPAÇO!")

    def _habilidade_putin(self, fase: Fase) -> None:
        if executar_missil_putin(self, fase):
            self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_PUTIN
        else:
            self._mostrar_aviso_habilidade(fase, "PAREDE NA FRENTE!")

    def _habilidade_bolsonaro(self, fase: Fase) -> None:
        if executar_modo_jacare(self, fase):
            self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_BOLSONARO

    def _habilidade_lula(self, fase: Fase) -> None:
        if self._habilidade_roubada is None:
            achado = encontrar_alvo_roubo(self, fase)
            if achado is None:
                self._mostrar_aviso_habilidade(fase, "CHEGA MAIS PERTO!")
                return
            _, poder = achado
            self._habilidade_roubada = poder
            GerenciadorSom.instancia().tocar("roubar")
            GerenciadorSom.instancia().tocar_fala(self.id_presidente, "habilidade")
            fase.adicionar_texto_flutuante(
                f"ROUBOU: {NOMES_PODERES[poder]}!",
                self.x,
                self.y - 32,
                CORES_PODERES["lula"],
            )
            return

        poder_atual = self._habilidade_roubada
        usou = executar_poder_por_tipo(
            poder_atual, self, fase, self._blocos_criados, max_muros=None
        )
        if usou:
            self._habilidade_roubada = None
            self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_LULA
        elif poder_atual == "trump":
            self._mostrar_aviso_habilidade(fase, "SEM ESPAÇO!")
        elif poder_atual == "putin":
            self._mostrar_aviso_habilidade(fase, "PAREDE NA FRENTE!")

    # --- habilidades clássicas (mantidas para compatibilidade) -----------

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
        """Executa a habilidade especial do presidente/classe escolhido pelo jogador."""
        if not self.habilidade_pronta:
            return
        if self._classe == "trump":
            self._habilidade_trump(fase)
        elif self._classe == "putin":
            self._habilidade_putin(fase)
        elif self._classe == "lula":
            self._habilidade_lula(fase)
        elif self._classe == "bolsonaro":
            self._habilidade_bolsonaro(fase)
        elif self._classe == "kicker":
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
        self._aviso_habilidade_cd = max(0.0, self._aviso_habilidade_cd - dt)
        if self._classe == "lula" and self.habilidade_pronta and self._habilidade_roubada is None:
            achado = encontrar_alvo_roubo(self, fase)
            self._alvo_roubo_atual = achado[1] if achado is not None else None
        else:
            self._alvo_roubo_atual = None
        self.processar_input(fase)
        self._atualizar_arma(dt)
        self._atualizar_efeitos_combatente(dt, fase)
        self.mover(self._direcao_x, self._direcao_y, dt, fase)
        self._atualizar_animacao(dt)
