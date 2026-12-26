"""Testes do sistema de mapas. Rodar na raiz do projeto: python -m unittest discover -s tests -t ."""
from __future__ import annotations

import os
import random
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from bomb_royale.combatente import Combatente  # noqa: E402
from bomb_royale.configuracoes import (  # noqa: E402
    COLUNAS,
    COR_MAPA_DESTRUTIVEL,
    COR_MAPA_LIVRE,
    COR_MAPA_PAREDE,
    LINHAS,
    MAX_COMBATENTES,
    PASTA_MAPAS,
)
from bomb_royale.fase import Fase  # noqa: E402
from bomb_royale.inimigo_bot import InimigoBot  # noqa: E402
from bomb_royale.jogo import Jogo  # noqa: E402
from bomb_royale.mapa import Mapa, MapaInvalidoError, TipoCelula  # noqa: E402
from bomb_royale.temas import TEMA_PADRAO, TEMAS_MAPA, obter_tema_mapa  # noqa: E402

P, D, L = TipoCelula.PAREDE, TipoCelula.DESTRUTIVEL, TipoCelula.LIVRE


def grade_valida() -> list[list[TipoCelula]]:
    """Arena clássica: borda e pilares em parede, resto livre."""
    return [
        [
            P if coluna in (0, COLUNAS - 1) or linha in (0, LINHAS - 1) or (coluna % 2 == 0 and linha % 2 == 0) else L
            for coluna in range(COLUNAS)
        ]
        for linha in range(LINHAS)
    ]


def salvar_png(pasta: Path, nome: str, largura: int, altura: int, cor_extra=None) -> Path:
    superficie = pygame.Surface((largura, altura))
    superficie.fill(COR_MAPA_LIVRE)
    if cor_extra is not None:
        superficie.set_at((1, 1), cor_extra)
    caminho = pasta / nome
    pygame.image.save(superficie, str(caminho))
    return caminho


class TestMapa(unittest.TestCase):
    def test_mapas_da_pasta_sao_validos(self) -> None:
        arquivos = Mapa.listar()
        self.assertTrue(arquivos, f"nenhum .png em {PASTA_MAPAS}")
        for arquivo in arquivos:
            mapa = Mapa.carregar(arquivo)
            self.assertEqual(len(mapa.spawns), MAX_COMBATENTES)

    def test_default_tem_cantos_e_centro_livres(self) -> None:
        mapa = Mapa.carregar(PASTA_MAPAS / "default.png")
        for coluna, linha in mapa.spawns + [mapa.centro]:
            self.assertIs(mapa.tipo(coluna, linha), L)

    def test_fora_da_grade_conta_como_parede(self) -> None:
        mapa = Mapa(grade_valida())
        self.assertTrue(mapa.eh_parede(-1, 0))
        self.assertTrue(mapa.eh_parede(COLUNAS, LINHAS))
        self.assertFalse(mapa.eh_parede(1, 1))

    def test_tamanho_errado(self) -> None:
        with self.assertRaisesRegex(MapaInvalidoError, "15x13"):
            Mapa([[P, P], [P, P]])

    def test_borda_precisa_ser_parede(self) -> None:
        grade = grade_valida()
        grade[0][3] = L
        with self.assertRaisesRegex(MapaInvalidoError, "borda"):
            Mapa(grade)

    def test_canto_bloqueado(self) -> None:
        grade = grade_valida()
        grade[1][1] = D
        with self.assertRaisesRegex(MapaInvalidoError, "livre"):
            Mapa(grade)

    def test_canto_sem_espaco(self) -> None:
        grade = grade_valida()
        grade[1][2] = D
        grade[2][1] = D
        with self.assertRaisesRegex(MapaInvalidoError, "células livres"):
            Mapa(grade)

    def test_centro_bloqueado(self) -> None:
        grade = grade_valida()
        grade[LINHAS // 2][COLUNAS // 2] = D
        with self.assertRaisesRegex(MapaInvalidoError, "centro"):
            Mapa(grade)

    def test_png_com_cor_desconhecida(self) -> None:
        with tempfile.TemporaryDirectory() as pasta:
            caminho = salvar_png(Path(pasta), "x.png", COLUNAS, LINHAS, cor_extra=(255, 0, 0))
            with self.assertRaisesRegex(MapaInvalidoError, r"coluna 1, linha 1"):
                Mapa.carregar(caminho)

    def test_png_com_tamanho_errado(self) -> None:
        with tempfile.TemporaryDirectory() as pasta:
            caminho = salvar_png(Path(pasta), "x.png", 10, 10)
            with self.assertRaisesRegex(MapaInvalidoError, "15x13"):
                Mapa.carregar(caminho)

    def test_pasta_sem_mapas(self) -> None:
        with tempfile.TemporaryDirectory() as pasta:
            with self.assertRaises(MapaInvalidoError):
                Mapa.sortear(Path(pasta))

    def test_paleta_usa_as_cores_da_configuracao(self) -> None:
        self.assertEqual(Mapa.PALETA[COR_MAPA_PAREDE], P)
        self.assertEqual(Mapa.PALETA[COR_MAPA_DESTRUTIVEL], D)
        self.assertEqual(Mapa.PALETA[COR_MAPA_LIVRE], L)

    def test_temas_dos_mapas_existem_e_aplicam_estilo_nos_blocos(self) -> None:
        pygame.init()
        pygame.display.set_mode((1, 1))
        for arquivo in Mapa.listar():
            mapa = Mapa.carregar(arquivo)
            tema = obter_tema_mapa(mapa.nome)
            self.assertIn(mapa.nome, TEMAS_MAPA)
            self.assertTrue(tema.imagem_fundo.exists(), f"Fundo ausente: {tema.imagem_fundo}")
            fase = Fase(mapa)
            self.assertEqual(fase.tema, tema)
            self.assertTrue(fase.blocos)
            self.assertTrue(all(bloco.estilo == tema.estilo for bloco in fase.blocos))

    def test_mapa_desconhecido_usa_tema_padrao(self) -> None:
        self.assertEqual(obter_tema_mapa("mapa_futuro_qualquer"), TEMA_PADRAO)


class TestPartida(unittest.TestCase):
    def test_quatro_combatentes_um_em_cada_canto(self) -> None:
        for semente in range(5):
            random.seed(semente)
            jogo = Jogo()
            combatentes = [e for e in jogo.fase.entidades if isinstance(e, Combatente)]
            self.assertEqual(len(combatentes), MAX_COMBATENTES)
            self.assertEqual(sum(isinstance(c, InimigoBot) for c in combatentes), MAX_COMBATENTES - 1)
            self.assertEqual({c.celula for c in combatentes}, set(jogo.fase.mapa.spawns))
            self.assertEqual(len({type(c) for c in combatentes}), MAX_COMBATENTES)

    def test_jogador_sempre_no_canto_superior_esquerdo(self) -> None:
        random.seed(1)
        jogo = Jogo()
        self.assertEqual(jogo.jogador.celula, jogo.fase.mapa.spawns[0])

    def test_os_cinco_tipos_de_bot_aparecem_ao_longo_das_partidas(self) -> None:
        tipos: set[str] = set()
        for semente in range(25):
            random.seed(semente)
            jogo = Jogo()
            tipos |= {type(c).__name__ for c in jogo.fase.entidades if isinstance(c, InimigoBot)}
        self.assertEqual(len(tipos), 5)

    def test_arena_segue_o_mapa(self) -> None:
        random.seed(0)
        jogo = Jogo()
        mapa = jogo.fase.mapa
        destrutiveis = jogo.fase.celulas_destrutiveis()
        for linha in range(LINHAS):
            for coluna in range(COLUNAS):
                esperado = mapa.tipo(coluna, linha) is D
                self.assertEqual((coluna, linha) in destrutiveis, esperado)

    def test_celula_livre_aleatoria_esta_livre(self) -> None:
        random.seed(0)
        jogo = Jogo()
        for _ in range(50):
            celula = jogo.fase.celula_livre_aleatoria()
            self.assertIsNotNone(celula)
            assert celula is not None
            self.assertIs(jogo.fase.mapa.tipo(*celula), L)
            self.assertNotIn(celula, jogo.fase.celulas_bloqueadas())

    def test_partida_roda_sem_erro(self) -> None:
        random.seed(3)
        jogo = Jogo()
        for _ in range(900):
            jogo._atualizar(1 / 30)
            jogo._desenhar()


if __name__ == "__main__":
    unittest.main()
