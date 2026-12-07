from bomb_royale.jogo import Jogo


def main() -> None:
    jogo = Jogo(iniciar_no_menu=True)
    jogo.loop_principal()


if __name__ == "__main__":
    main()

