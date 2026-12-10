import logging
import threading
import time

from src.application.emitir_boletas import EmitirBoletas

_REGISTRO = logging.getLogger(__name__)


class TareaEmision:
    """Adaptador de entrada que reintenta de forma periódica las emisiones pendientes.

    La cadencia se mide en segundos reales y no depende del puerto Reloj.
    """

    def __init__(self, emitir_boletas: EmitirBoletas, intervalo_segundos: int) -> None:
        self._emitir_boletas = emitir_boletas
        # Una espera mayor que TIMEOUT_MAX provoca OverflowError.
        self._intervalo = min(intervalo_segundos, threading.TIMEOUT_MAX)
        self._detencion = threading.Event()
        self._hilo: threading.Thread | None = None

    def iniciar(self) -> None:
        """Arranca el hilo; la primera ejecución ocurre al cumplirse un intervalo."""
        if self._hilo is not None:
            return
        self._detencion.clear()
        self._hilo = threading.Thread(
            target=self._repetir,
            name="tarea-emision",
            daemon=True,
        )
        self._hilo.start()

    def detener(self) -> None:
        """Interrumpe la espera y aguarda a que termine la ejecución en curso."""
        if self._hilo is None:
            return
        self._detencion.set()
        self._hilo.join()
        self._hilo = None

    def _repetir(self) -> None:
        siguiente = time.monotonic() + self._intervalo
        while not self._detencion.wait(self._espera_hasta(siguiente)):
            # La cadencia se cuenta de inicio a inicio, no desde que termina la ejecución.
            siguiente = time.monotonic() + self._intervalo
            try:
                self._emitir_boletas.reintentarPendientes()
            except Exception:
                _REGISTRO.exception("Falló el reintento periódico de emisión de boletas.")

    @staticmethod
    def _espera_hasta(instante: float) -> float:
        return min(max(0.0, instante - time.monotonic()), threading.TIMEOUT_MAX)
