"""Define la clase Calculadora con operaciones básicas encadenables."""

from __future__ import annotations

from typing import Optional, Tuple


class Calculadora:
    """Gestiona un resultado acumulado y operaciones aritméticas básicas."""

    def __init__(self) -> None:
        self._resultado: Optional[float] = None

    @property
    def resultado(self) -> Optional[float]:
        """Devuelve el resultado acumulado actual."""
        return self._resultado

    def reiniciar(self) -> None:
        """Limpia el resultado acumulado."""
        self._resultado = None

    def sumar(self, primer: float, segundo: Optional[float] = None) -> float:
        """Suma valores y actualiza el resultado acumulado."""
        base, operando = self._preparar_operandos(primer, segundo)
        self._resultado = base + operando
        return self._resultado

    def restar(self, primer: float, segundo: Optional[float] = None) -> float:
        """Resta valores y actualiza el resultado acumulado."""
        base, operando = self._preparar_operandos(primer, segundo)
        self._resultado = base - operando
        return self._resultado

    def multiplicar(self, primer: float, segundo: Optional[float] = None) -> float:
        """Multiplica valores y actualiza el resultado acumulado."""
        base, operando = self._preparar_operandos(primer, segundo)
        self._resultado = base * operando
        return self._resultado

    def dividir(self, primer: float, segundo: Optional[float] = None) -> float:
        """Divide valores y actualiza el resultado acumulado."""
        base, operando = self._preparar_operandos(primer, segundo)
        if operando == 0:
            raise ZeroDivisionError("No se puede dividir entre cero.")
        self._resultado = base / operando
        return self._resultado

    def _preparar_operandos(
        self,
        primer: float,
        segundo: Optional[float],
    ) -> Tuple[float, float]:
        """Determina los operandos usando el resultado previo cuando corresponde."""
        if segundo is None:
            if self._resultado is None:
                raise ValueError("Se necesitan dos operandos la primera vez.")
            return self._resultado, float(primer)
        return float(primer), float(segundo)
