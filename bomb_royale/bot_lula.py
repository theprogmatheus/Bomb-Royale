from __future__ import annotations

from typing import TYPE_CHECKING

from .bloco import Bloco
from .configuracoes import COOLDOWN_HABILIDADE_LULA, SPRITE_LULA
from .inimigo_bot import InimigoBot
from .poderes import (
    CORES_PODERES,
    NOMES_PODERES,
    encontrar_alvo_roubo,
    executar_poder_por_tipo,
)
from .som import GerenciadorSom

if TYPE_CHECKING:
    from .fase import Fase


class BotLula(InimigoBot):
    def __init__(self, x: float, y: float) -> None:
        super().__init__("Lula", x, y, SPRITE_LULA, pais="BR", id_presidente="lula")
        self._tempo_recarga_habilidade: float = 3.0
        self._habilidade_roubada: str | None = None
        self._delay_uso_roubada: float = 0.0
        self._blocos_criados: list[Bloco] = []

    @property
    def habilidade_roubada(self) -> str | None:
        return self._habilidade_roubada

    @property
    def poder_roubavel(self) -> str | None:
        return self._habilidade_roubada

    @property
    def habilidade_pronta(self) -> bool:
        return self._tempo_recarga_habilidade <= 0

    def tomar_decisao(self, fase: Fase) -> None:
        self.escolher_direcao_aleatoria()

    def usar_habilidade(self, fase: Fase) -> None:
        if not self.habilidade_pronta:
            return

        # Passo 1: roubar a habilidade do combatente mais próximo sem tirar dele
        if self._habilidade_roubada is None:
            achado = encontrar_alvo_roubo(self, fase)
            if achado is None:
                return
            _, poder = achado
            self._habilidade_roubada = poder
            self._delay_uso_roubada = 0.9
            GerenciadorSom.instancia().tocar("roubar")
            GerenciadorSom.instancia().tocar_fala(self.id_presidente, "habilidade")
            fase.adicionar_texto_flutuante(
                f"ROUBOU: {NOMES_PODERES[poder]}!",
                self.x,
                self.y - 32,
                CORES_PODERES["lula"],
            )
            return

        # Passo 2: usar a habilidade roubada e entrar em cooldown
        poder = self._habilidade_roubada
        if poder == "putin":
            direcao_alvo = self._direcao_para_rival_em_linha(fase, atravessar_muro_trump=True)
            if direcao_alvo is None:
                return
            self._atualizar_direcao_visual(*direcao_alvo)
        elif poder == "bolsonaro":
            if not self._tem_rival_perto(fase, distancia_max=6.5):
                return

        usou = executar_poder_por_tipo(
            poder, self, fase, self._blocos_criados, checar_auto_prisao=True
        )
        if usou:
            self._habilidade_roubada = None
            self._tempo_recarga_habilidade = COOLDOWN_HABILIDADE_LULA

    def atualizar(self, dt: float, fase: Fase) -> None:
        self._tempo_recarga_habilidade = max(0.0, self._tempo_recarga_habilidade - dt)
        self._delay_uso_roubada = max(0.0, self._delay_uso_roubada - dt)
        if self.habilidade_pronta:
            if self._habilidade_roubada is None or self._delay_uso_roubada <= 0:
                self.usar_habilidade(fase)
        super().atualizar(dt, fase)
