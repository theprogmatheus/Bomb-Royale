from __future__ import annotations

from collections import deque

from .configuracoes import COLUNAS, LINHAS

Celula = tuple[int, int]


class Navegacao:
    """Busca de caminho no grid da arena (utilitário estático, como `Colisor`)."""

    DIRECOES: tuple[Celula, ...] = ((-1, 0), (1, 0), (0, -1), (0, 1))

    @staticmethod
    def dentro_do_grid(coluna: int, linha: int) -> bool:
        return 0 <= coluna < COLUNAS and 0 <= linha < LINHAS

    @staticmethod
    def vizinhas_livres(origem: Celula, bloqueadas: set[Celula]) -> list[Celula]:
        coluna, linha = origem
        vizinhas = [(coluna + dc, linha + dl) for dc, dl in Navegacao.DIRECOES]
        return [
            celula
            for celula in vizinhas
            if Navegacao.dentro_do_grid(*celula) and celula not in bloqueadas
        ]

    @staticmethod
    def caminho_ate_seguranca(
        origem: Celula,
        bloqueadas: set[Celula],
        perigo: set[Celula],
        max_passos: int,
    ) -> list[Celula] | None:
        """Menor caminho (sem incluir a origem) até a célula segura mais próxima.

        Devolve [] se a origem já está segura e None se não há saída em
        `max_passos` passos. A origem pode estar "bloqueada" (ex.: bomba
        recém-solta sob o combatente): sair dela é sempre permitido.
        """
        if origem not in perigo:
            return []
        anteriores: dict[Celula, Celula | None] = {origem: None}
        fila: deque[tuple[Celula, int]] = deque([(origem, 0)])
        while fila:
            atual, passos = fila.popleft()
            if passos >= max_passos:
                continue
            for vizinha in Navegacao.vizinhas_livres(atual, bloqueadas):
                if vizinha in anteriores:
                    continue
                anteriores[vizinha] = atual
                if vizinha not in perigo:
                    return Navegacao._reconstruir(vizinha, anteriores)
                fila.append((vizinha, passos + 1))
        return None

    @staticmethod
    def _reconstruir(destino: Celula, anteriores: dict[Celula, Celula | None]) -> list[Celula]:
        caminho: list[Celula] = []
        atual: Celula | None = destino
        while atual is not None and anteriores[atual] is not None:
            caminho.append(atual)
            atual = anteriores[atual]
        caminho.reverse()
        return caminho
