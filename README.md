# BOMB ROYALE

Bomb Royale é uma adaptação de Bomberman desenvolvida sob o paradigma orientado a objetos em Python com
Pygame. Em vez de labirintos contra monstros estáticos, a partida ocorre em formato Battle Royale: o jogador enfrenta
bots autônomos (`BotBuilder`, `BotKicker`, `BotJumper`, `BotSmoker` e `BotAngel`) que disputam o controle da arena com
regras e objetivos idênticos aos do jogador humano (destruir blocos, coletar itens e eliminar rivais). O último
combatente vivo vence a partida.

## Como executar

Requisitos: Python 3 (testado com 3.13).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

No Windows, use `.venv\Scripts\pip` e `.venv\Scripts\python` no lugar de `.venv/bin/pip` e `.venv/bin/python`.

O ponto de entrada do jogo é o arquivo `main.py`.

## Controles

| Tecla | Ação |
|---|---|
| `W` / `A` / `S` / `D` ou setas | Mover o jogador |
| `Espaço` | Soltar bomba / disparar arma equipada |
| `E` | Usar habilidade especial |
| `R` | Reiniciar partida na tela de fim de jogo |
| `ESC` | Sair do jogo |

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `main.py` | Ponto de entrada |
| `bomb_royale/` | Código-fonte (entidades, armas, bots, fábrica, placar e HUD) |
| `assets/` | Imagens e sprite sheets |
| `docs/` | Proposta do jogo, diagrama de classes, tarefas e registro de uso de IA |
