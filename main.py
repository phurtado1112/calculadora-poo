"""Punto de entrada para la calculadora con interfaz gráfica."""

from gui import CalculadoraGUI


def main() -> None:
    """Inicializa la aplicación visual."""
    gui = CalculadoraGUI()
    gui.mainloop()


if __name__ == "__main__":
    main()
