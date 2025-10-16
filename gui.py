"""Interfaz grafica para la calculadora usando Tkinter."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Dict, Optional

from calculadora import Calculadora


VENTANA_DIMENSIONES = "360x540"
FUENTE_EXPRESION = ("Segoe UI", 14)
FUENTE_DISPLAY = ("Segoe UI", 26)
ESTILO_BOTON = "Calculadora.TButton"


class CalculadoraGUI(tk.Tk):
    """Ventana principal de la calculadora."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Calculadora POO")
        self.geometry(VENTANA_DIMENSIONES)
        self.resizable(False, False)
        self.columnconfigure(0, weight=1)

        self.calculadora = Calculadora()
        self._buffer_valor: Optional[float] = None
        self._operador_pendiente: Optional[str] = None
        self._input_actual = ""
        self._historial_visible = False
        self._marco_historial: Optional[ttk.Frame] = None
        self._lista_historial: Optional[tk.Listbox] = None

        self._display_var = tk.StringVar(value="0")
        self._expresion_var = tk.StringVar(value="")

        self._operaciones: Dict[str, Callable[[float, Optional[float]], float]] = {
            "+": self.calculadora.sumar,
            "-": self.calculadora.restar,
            "*": self.calculadora.multiplicar,
            "/": self.calculadora.dividir,
        }

        self._configurar_estilos()
        self._crear_componentes()

    def _configurar_estilos(self) -> None:
        """Define estilos para agrandar la ventana y los controles."""
        estilo = ttk.Style(self)
        estilo.configure(ESTILO_BOTON, font=("Segoe UI", 14), padding=8)

    def _crear_componentes(self) -> None:
        """Crea los widgets de la interfaz."""
        marco_display = ttk.Frame(self, padding=18)
        marco_display.grid(row=0, column=0, sticky="ew")

        expresion = ttk.Label(
            marco_display,
            textvariable=self._expresion_var,
            anchor="e",
            font=FUENTE_EXPRESION,
        )
        expresion.grid(row=0, column=0, sticky="ew")

        display = ttk.Entry(
            marco_display,
            textvariable=self._display_var,
            font=FUENTE_DISPLAY,
            justify="right",
            state="readonly",
        )
        display.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        marco_display.columnconfigure(0, weight=1)

        marco_botones = ttk.Frame(self, padding=18)
        marco_botones.grid(row=1, column=0, sticky="nsew")
        for indice in range(4):
            marco_botones.columnconfigure(indice, weight=1)
        for fila in range(5):
            marco_botones.rowconfigure(fila, weight=1)

        botones_numeros = [
            ("7", 0, 0),
            ("8", 0, 1),
            ("9", 0, 2),
            ("4", 1, 0),
            ("5", 1, 1),
            ("6", 1, 2),
            ("1", 2, 0),
            ("2", 2, 1),
            ("3", 2, 2),
            ("0", 3, 0),
            (".", 3, 1),
        ]

        for texto, fila, col in botones_numeros:
            ttk.Button(
                marco_botones,
                text=texto,
                command=lambda t=texto: self._manejar_digito(t),
                style=ESTILO_BOTON,
            ).grid(row=fila, column=col, padx=6, pady=6, sticky="nsew")

        ttk.Button(
            marco_botones,
            text="=",
            command=self._manejar_igual,
            style=ESTILO_BOTON,
        ).grid(row=3, column=2, padx=6, pady=6, sticky="nsew")

        operaciones = [
            ("+", 0),
            ("-", 1),
            ("*", 2),
            ("/", 3),
        ]

        for texto, fila in operaciones:
            ttk.Button(
                marco_botones,
                text=texto,
                command=lambda op=texto: self._manejar_operador(op),
                style=ESTILO_BOTON,
            ).grid(row=fila, column=3, padx=(12, 6), pady=6, sticky="nsew")

        ttk.Button(
            marco_botones,
            text="C",
            command=self._reiniciar,
            style=ESTILO_BOTON,
        ).grid(row=4, column=0, columnspan=2, padx=6, pady=(12, 6), sticky="nsew")

        ttk.Button(
            marco_botones,
            text="CE",
            command=self._limpiar_entrada,
            style=ESTILO_BOTON,
        ).grid(row=4, column=2, padx=6, pady=(12, 6), sticky="nsew")

        ttk.Button(
            marco_botones,
            text="Historial",
            command=self._alternar_historial,
            style=ESTILO_BOTON,
        ).grid(row=4, column=3, padx=(12, 6), pady=(12, 6), sticky="nsew")

        self._marco_historial = ttk.Frame(self, padding=18)
        self._lista_historial = tk.Listbox(
            self._marco_historial,
            height=12,
            width=38,
        )
        self._lista_historial.pack(fill="both", expand=True)

    def _manejar_digito(self, valor: str) -> None:
        """Concatena el digito al numero actual y actualiza el visor."""
        if valor == ".":
            if "." in self._input_actual:
                return
            if not self._input_actual:
                self._input_actual = "0"
            self._input_actual = f"{self._input_actual}."
        else:
            self._input_actual = f"{self._input_actual}{valor}"
            self._input_actual = self._input_actual.lstrip("0") or "0"
        self._display_var.set(self._input_actual)

    def _manejar_operador(self, operador: str) -> None:
        """Administra el flujo cuando se selecciona un operador."""
        if self._operador_pendiente and self._input_actual:
            self._ejecutar_operacion()
        elif self.calculadora.resultado is None and self._input_actual:
            self._buffer_valor = float(self._input_actual)
            self.calculadora.reiniciar()

        self._operador_pendiente = operador
        self._expresion_var.set(f"{self._display_var.get()} {operador}")
        self._input_actual = ""

    def _manejar_igual(self) -> None:
        """Resuelve la operacion pendiente."""
        if not self._operador_pendiente or not self._input_actual:
            return
        self._ejecutar_operacion()
        self._operador_pendiente = None
        self._expresion_var.set("")

    def _ejecutar_operacion(self) -> None:
        """Procesa la operacion con la calculadora y actualiza el historial."""
        if not self._operador_pendiente:
            return

        operacion = self._operaciones[self._operador_pendiente]
        segundo = float(self._input_actual)

        try:
            if self.calculadora.resultado is None:
                if self._buffer_valor is None:
                    self._buffer_valor = segundo
                    self._display_var.set(str(self._buffer_valor))
                    self._input_actual = ""
                    return
                resultado = operacion(self._buffer_valor, segundo)
            else:
                resultado = operacion(segundo)
        except ZeroDivisionError as error:
            self._display_var.set("Error")
            self._expresion_var.set(str(error))
            self._input_actual = ""
            return

        expresion = f"{self._expresion_var.get()} {self._input_actual}"
        self._agregar_historial(f"{expresion} = {resultado}")

        self._display_var.set(str(resultado))
        self._input_actual = ""
        self._buffer_valor = None
        self._expresion_var.set(str(resultado))

    def _agregar_historial(self, entrada: str) -> None:
        """Registra las operaciones realizadas."""
        if self._lista_historial is None:
            return
        self._lista_historial.insert(tk.END, entrada)
        self._lista_historial.see(tk.END)

    def _reiniciar(self) -> None:
        """Reinicia la calculadora y la interfaz."""
        self.calculadora.reiniciar()
        self._buffer_valor = None
        self._operador_pendiente = None
        self._input_actual = ""
        self._display_var.set("0")
        self._expresion_var.set("")

    def _limpiar_entrada(self) -> None:
        """Limpia la entrada actual sin reiniciar el resultado acumulado."""
        self._input_actual = ""
        self._display_var.set("0")

    def _alternar_historial(self) -> None:
        """Muestra u oculta el historial de operaciones."""
        if self._historial_visible:
            self._marco_historial.grid_remove()
            self._historial_visible = False
        else:
            self._marco_historial.grid(row=2, column=0, sticky="nsew")
            self._historial_visible = True


if __name__ == "__main__":
    gui = CalculadoraGUI()
    gui.mainloop()
