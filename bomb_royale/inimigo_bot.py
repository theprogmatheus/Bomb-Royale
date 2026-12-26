from __future__ import annotations

import pygame
import math
import random
from abc import abstractmethod
from typing import ClassVar, TYPE_CHECKING

from .arma_bomba import ArmaBomba
from .arma_canhao import ArmaCanhao
from .bloco import Bloco
from .colisor import Colisor
from .combatente import Combatente
from .configuracoes import TAMANHO_CELULA, TEMPO_AVISO_GOLPE, VELOCIDADE_INIMIGO
from .navegacao import Celula, Navegacao

if TYPE_CHECKING:
    from pathlib import Path
    from .fase import Fase
    from collections.abc import Callable


class InimigoBot(Combatente):
    DIRECOES: ClassVar[list[tuple[int, int]]] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    INTERVALO_DECISAO: ClassVar[float] = 1.0
    # Espera aleatória entre uma bomba e a próxima, para o bot não sair bombardeando.
    INTERVALO_BOMBA: ClassVar[tuple[float, float]] = (1.5, 4.0)
    # Só solta a bomba se houver rota de fuga com no máximo este número de células.
    MAX_PASSOS_FUGA: ClassVar[int] = 4
    # Busca de alvo: até onde procurar, de quanto em quanto tempo replanejar e
    # quantas células um rival "vale" a mais que um bloco destrutível.
    MAX_PASSOS_ALVO: ClassVar[int] = 14
    INTERVALO_REPLANEJAR: ClassVar[float] = 0.6
    BONUS_RIVAL: ClassVar[int] = 4

    def __init__(
        self,
        nome: str,
        x: float,
        y: float,
        caminho_sprite: str | Path,
        pais: str = "",
        id_presidente: str | None = None,
    ) -> None:
        super().__init__(
            nome,
            x,
            y,
            VELOCIDADE_INIMIGO,
            caminho_sprite,
            pais=pais,
            id_presidente=id_presidente,
        )
        self._direcao_x: int = 0
        self._direcao_y: int = 0
        self._tempo_desde_decisao: float = self.INTERVALO_DECISAO
        self._tempo_ate_bomba: float = random.uniform(*self.INTERVALO_BOMBA)
        # Rota até o ponto de onde vale soltar uma bomba (lista de células).
        self._rota: list[Celula] = []
        self._esperando: bool = False
        self._tempo_ate_replanejar: float = 0.0
        self._tempo_mira: float = 0.0
        self._disparo_mirado: Callable[[], None] | None = None
        self._celulas_mira: list[Celula] = []

    @property
    def mirando(self) -> bool:
        return self._disparo_mirado is not None

    def _comecar_mira(
        self, fase: Fase, direcao: tuple[int, int], disparo: Callable[[], None]
    ) -> None:
        self._atualizar_direcao_visual(*direcao)
        self._celulas_mira = []
        coluna, linha = self.celula
        destrutiveis = fase.celulas_destrutiveis()
        while True:
            coluna += direcao[0]
            linha += direcao[1]
            if fase.mapa.eh_parede(coluna, linha):
                break
            self._celulas_mira.append((coluna, linha))
            if (coluna, linha) in destrutiveis:
                break
        self._tempo_mira = TEMPO_AVISO_GOLPE
        self._disparo_mirado = disparo

    def _cancelar_mira(self) -> None:
        self._disparo_mirado = None
        self._celulas_mira = []

    def _continuar_mira(self, dt: float) -> None:
        self._movendo = False
        self._tempo_mira -= dt
        if self._tempo_mira <= 0:
            disparo = self._disparo_mirado
            self._cancelar_mira()
            disparo()

    def desenhar(self, tela: pygame.Surface) -> None:
        if self.mirando:
            aviso = pygame.Surface((TAMANHO_CELULA, TAMANHO_CELULA), pygame.SRCALPHA)
            forte = int(self._tempo_mira * 12) % 2 == 0
            aviso.fill((255, 50, 40, 130 if forte else 60))
            for coluna, linha in self._celulas_mira:
                tela.blit(aviso, (coluna * TAMANHO_CELULA, linha * TAMANHO_CELULA))
        super().desenhar(tela)
        

    @abstractmethod
    def tomar_decisao(self, fase: Fase) -> None:
        pass

    def escolher_direcao_aleatoria(self) -> None:
        self._direcao_x, self._direcao_y = random.choice(self.DIRECOES)
        self._tempo_desde_decisao = 0.0

    # --- percepção -------------------------------------------------------

    def _vizinha(self, direcao: tuple[int, int]) -> Celula:
        coluna, linha = self.celula
        return coluna + direcao[0], linha + direcao[1]

    def _evitar_perigo(self, fase: Fase, perigo: set[Celula]) -> None:
        """Se a direção atual leva a uma célula de explosão, troca por outra segura."""
        direcao = (self._direcao_x, self._direcao_y)
        if direcao == (0, 0) or self._vizinha(direcao) not in perigo:
            return
        bloqueadas = fase.celulas_bloqueadas()
        seguras = [
            d
            for d in self.DIRECOES
            if self._vizinha(d) not in perigo
            and self._vizinha(d) not in bloqueadas
            and Navegacao.dentro_do_grid(*self._vizinha(d))
        ]
        if seguras:
            self._direcao_x, self._direcao_y = random.choice(seguras)
        else:
            self._direcao_x, self._direcao_y = 0, 0

    def _fugir(self, fase: Fase, perigo: set[Celula]) -> None:
        """Anda pelo menor caminho até a célula segura mais próxima."""
        caminho = Navegacao.caminho_ate_seguranca(
            self.celula, fase.celulas_bloqueadas(), perigo, max_passos=12
        )
        if not caminho:
            self.escolher_direcao_aleatoria()
            return
        coluna, linha = self.celula
        proxima_coluna, proxima_linha = caminho[0]
        self._direcao_x = proxima_coluna - coluna
        self._direcao_y = proxima_linha - linha

    def _tem_rival_perto(self, fase: Fase, distancia_max: float = 6.0) -> bool:
        col0, lin0 = self.celula
        for col, lin in self._celulas_dos_rivais(fase):
            if math.hypot(col - col0, lin - lin0) <= distancia_max:
                return True
        return False

    def _direcao_para_rival_em_linha(
        self, fase: Fase, atravessar_muro_trump: bool = False
    ) -> tuple[int, int] | None:
        """Retorna (dx, dy) se houver rival alinhado sem parede/bloco comum bloqueando."""
        col0, lin0 = self.celula
        rivais = self._celulas_dos_rivais(fase)
        if not rivais:
            return None
        for dx, dy in self.DIRECOES:
            c, l = col0, lin0
            while True:
                c += dx
                l += dy
                if fase.mapa.eh_parede(c, l):
                    break
                if (c, l) in rivais:
                    return (dx, dy)
                bloqueado = False
                for e in fase.obter_entidades(c, l):
                    if not e.ativo:
                        continue
                    if isinstance(e, Bloco):
                        if e.eh_muro_trump and atravessar_muro_trump:
                            # Permite tentar atirar mesmo com muro do Trump para o counter acontecer na arena!
                            continue
                        bloqueado = True
                        break
                if bloqueado:
                    break
        return None

    def _perseguir_rival_jacare(self, fase: Fase, perigo: set[Celula]) -> bool:
        """No Modo Jacaré, usa BFS para correr direto atrás do rival mais próximo."""
        rivais = self._celulas_dos_rivais(fase)
        if not rivais:
            return False
        bloqueadas = fase.celulas_bloqueadas()
        ordem, anteriores = Navegacao.alcancaveis(self.celula, bloqueadas, perigo, max_passos=16)
        melhor_celula: Celula | None = None
        melhor_dist = float("inf")
        for celula, _ in ordem:
            if celula in rivais:
                melhor_celula = celula
                break
            d = min(abs(celula[0] - r[0]) + abs(celula[1] - r[1]) for r in rivais)
            if d < melhor_dist:
                melhor_dist = d
                melhor_celula = celula
        if melhor_celula is None or melhor_celula == self.celula:
            return False
        caminho = Navegacao.caminho_ate(melhor_celula, anteriores)
        if not caminho:
            return False
        col, lin = self.celula
        self._direcao_x = caminho[0][0] - col
        self._direcao_y = caminho[0][1] - lin
        return True

    # --- ataque ----------------------------------------------------------

    def _celulas_dos_rivais(self, fase: Fase) -> set[Celula]:
        return {
            e.celula
            for e in fase.entidades
            if isinstance(e, Combatente) and e.ativo and e is not self
        }

    def _avaliar_ponto(
        self,
        fase: Fase,
        celula: Celula,
        raio: int,
        destrutiveis: set[Celula],
        rivais: set[Celula],
        bloqueadas: set[Celula],
        perigo: set[Celula],
    ) -> str | None:
        """Diz o que uma bomba solta em `celula` atingiria ("rival" ou "bloco"),
        ou None se não atinge nada ou se não haveria rota de fuga."""
        alcance = fase.celulas_de_alcance(*celula, raio, destrutiveis)
        if any(c in rivais for c in alcance):
            alvo = "rival"
        elif any(c in destrutiveis for c in alcance if c != celula):
            alvo = "bloco"
        else:
            return None
        rota = Navegacao.caminho_ate_seguranca(
            celula, bloqueadas, perigo | set(alcance), self.MAX_PASSOS_FUGA
        )
        return alvo if rota is not None else None

    def _tentar_disparar_canhao(self, fase: Fase) -> bool:
        """Se o bot coletou o Canhão Direcional, mira e dispara quando alinhado com um rival."""
        if not isinstance(self.arma, ArmaCanhao) or not self.arma.pronta:
            return False
        direcao = self._direcao_para_rival_em_linha(fase, atravessar_muro_trump=False)
        if direcao is None:
            return False
        self._atualizar_direcao_visual(*direcao)
        self.arma.disparar(self, fase)
        return True

    def _tentar_soltar_bomba(self, fase: Fase, perigo: set[Celula]) -> None:
        if self._tempo_ate_bomba > 0:
            return
        arma = self.arma
        if isinstance(arma, ArmaCanhao):
            self._tentar_disparar_canhao(fase)
            return
        if not isinstance(arma, ArmaBomba) or not arma.pronta:
            return
        alvo = self._avaliar_ponto(
            fase,
            self.celula,
            arma.raio,
            fase.celulas_destrutiveis(),
            self._celulas_dos_rivais(fase),
            fase.celulas_bloqueadas(),
            perigo,
        )
        if alvo is None:
            return
        arma.disparar(self, fase)
        self._tempo_ate_bomba = random.uniform(*self.INTERVALO_BOMBA)

    # --- busca de alvo ---------------------------------------------------

    def _pode_atacar(self) -> bool:
        return isinstance(self.arma, ArmaBomba) and self.arma.pronta

    def _planejar(self, fase: Fase, perigo: set[Celula]) -> None:
        """Escolhe a célula mais próxima de onde vale soltar uma bomba e traça a rota."""
        arma = self.arma
        if not isinstance(arma, ArmaBomba):
            return
        bloqueadas = fase.celulas_bloqueadas()
        destrutiveis = fase.celulas_destrutiveis()
        rivais = self._celulas_dos_rivais(fase)
        ordem, anteriores = Navegacao.alcancaveis(
            self.celula, bloqueadas, perigo, self.MAX_PASSOS_ALVO
        )
        melhor: Celula | None = None
        melhor_pontos = 0
        for celula, passos in ordem:
            if melhor is not None and passos - self.BONUS_RIVAL >= melhor_pontos:
                break
            alvo = self._avaliar_ponto(
                fase, celula, arma.raio, destrutiveis, rivais, bloqueadas, perigo
            )
            if alvo is None:
                continue
            pontos = passos - (self.BONUS_RIVAL if alvo == "rival" else 0)
            if melhor is None or pontos < melhor_pontos:
                melhor, melhor_pontos = celula, pontos
        if melhor is None:
            self._rota = []
            self._esperando = False
            return
        self._rota = Navegacao.caminho_ate(melhor, anteriores)
        self._esperando = not self._rota

    def _rota_invalida(self, fase: Fase, perigo: set[Celula]) -> bool:
        if not self._rota:
            return False
        proxima = self._rota[0]
        return proxima in perigo or proxima in fase.celulas_bloqueadas()

    def _seguir_rota(self, dt: float, fase: Fase, perigo: set[Celula]) -> None:
        """Sem perigo, vai até um ponto de ataque; sem alvo, mantém o passeio aleatório."""
        if not self._pode_atacar():
            self._rota = []
            self._esperando = False
            return
        self._tempo_ate_replanejar -= dt
        if self._tempo_ate_replanejar <= 0 or self._rota_invalida(fase, perigo):
            self._planejar(fase, perigo)
            self._tempo_ate_replanejar = self.INTERVALO_REPLANEJAR

        tolerancia = max(4.0, 1.6 * self.velocidade * dt)
        while self._rota:
            centro_x, centro_y = Colisor.centro_da_celula(*self._rota[0])
            desvio_x, desvio_y = centro_x - self.x, centro_y - self.y
            if abs(desvio_x) > tolerancia or abs(desvio_y) > tolerancia:
                if abs(desvio_x) >= abs(desvio_y):
                    self._direcao_x, self._direcao_y = (1 if desvio_x > 0 else -1), 0
                else:
                    self._direcao_x, self._direcao_y = 0, (1 if desvio_y > 0 else -1)
                return
            self._rota.pop(0)
            self._esperando = not self._rota
        if self._esperando:
            self._direcao_x, self._direcao_y = 0, 0

    # --- laço principal --------------------------------------------------

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._atualizar_arma(dt)
        self._atualizar_efeitos_combatente(dt, fase)
        self._tempo_ate_bomba = max(0.0, self._tempo_ate_bomba - dt)
        perigo = fase.zona_de_perigo()
        fugindo = self.celula in perigo
        if self.mirando:
            if fugindo:
                self._cancelar_mira()
            else:
                self._continuar_mira(dt)
                self._atualizar_animacao(dt)
                return

        if fugindo:
            self._rota = []
            self._esperando = False
            self._tempo_ate_replanejar = 0.0
            self._fugir(fase, perigo)
        elif self.em_modo_jacare and self._perseguir_rival_jacare(fase, perigo):
            self._evitar_perigo(fase, perigo)
        else:
            self._tempo_desde_decisao += dt
            if self._tempo_desde_decisao >= self.INTERVALO_DECISAO:
                self.tomar_decisao(fase)
            self._seguir_rota(dt, fase, perigo)
            self._evitar_perigo(fase, perigo)
            self._tentar_soltar_bomba(fase, perigo)

        moveu = self.mover(self._direcao_x, self._direcao_y, dt, fase)
        if fugindo or self._esperando:
            pass
        elif not moveu:
            self._rota = []
            self._tempo_ate_replanejar = 0.0
            self.tomar_decisao(fase)
            self._evitar_perigo(fase, perigo)

        self._atualizar_animacao(dt)
