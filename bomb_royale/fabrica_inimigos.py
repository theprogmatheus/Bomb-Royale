from __future__ import annotations

from collections.abc import Callable
from typing import ClassVar, TYPE_CHECKING

from .bot_angel import BotAngel
from .bot_bolsonaro import BotBolsonaro
from .bot_builder import BotBuilder
from .bot_jumper import BotJumper
from .bot_kicker import BotKicker
from .bot_lula import BotLula
from .bot_putin import BotPutin
from .bot_smoker import BotSmoker
from .bot_trump import BotTrump

if TYPE_CHECKING:
    from .inimigo_bot import InimigoBot


class FabricaInimigos:
    TIPOS: ClassVar[dict[str, Callable[[float, float], InimigoBot]]] = {
        "builder": BotBuilder,
        "kicker": BotKicker,
        "jumper": BotJumper,
        "smoker": BotSmoker,
        "angel": BotAngel,
        "trump": BotTrump,
        "putin": BotPutin,
        "lula": BotLula,
        "bolsonaro": BotBolsonaro,
    }

    TIPOS_CLASSICOS: ClassVar[tuple[str, ...]] = ("builder", "kicker", "jumper", "smoker", "angel")
    TIPOS_PRESIDENTES: ClassVar[tuple[str, ...]] = ("trump", "putin", "lula", "bolsonaro")

    # Usar classmethod permite que caso uma subclasse de fábrica seja criada com outro dicionario o cls.TIPOS usará o da subclasse.

    @classmethod
    def criar(cls, tipo: str, x: float, y: float) -> InimigoBot:
        if tipo not in cls.TIPOS:
            raise ValueError(f"Tipo de inimigo desconhecido: {tipo}")
        return cls.TIPOS[tipo](x, y)
