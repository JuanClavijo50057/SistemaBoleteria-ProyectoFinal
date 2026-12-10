class Localidad:
    """Zona de aforo general de un evento, con su aforo y el precio de la boleta en COP."""

    def __init__(
        self,
        id: str,
        eventoId: str,
        nombre: str,
        aforo: int,
        precioBoleta: int,
    ) -> None:
        self._id = self._validar_texto_obligatorio(id, "id")
        self._evento_id = self._validar_texto_obligatorio(eventoId, "eventoId")
        self._nombre = self._validar_texto_obligatorio(nombre, "nombre")
        self._aforo = self._validar_entero_minimo(aforo, "aforo", 1)
        self._precio_boleta = self._validar_entero_minimo(precioBoleta, "precio", 0)

    @property
    def id(self) -> str:
        return self._id

    @property
    def eventoId(self) -> str:
        return self._evento_id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def aforo(self) -> int:
        return self._aforo

    @property
    def precioBoleta(self) -> int:
        return self._precio_boleta

    def editar(self, nombre: str, aforo: int, precioBoleta: int) -> None:
        """Actualiza los datos de la localidad; si alguno es inválido no cambia ninguno."""
        nombre_valido = self._validar_texto_obligatorio(nombre, "nombre")
        aforo_valido = self._validar_entero_minimo(aforo, "aforo", 1)
        precio_valido = self._validar_entero_minimo(precioBoleta, "precio", 0)

        self._nombre = nombre_valido
        self._aforo = aforo_valido
        self._precio_boleta = precio_valido

    def tieneNombreEquivalenteA(self, nombre: str) -> bool:
        """Compara nombres ignorando mayúsculas y espacios al inicio y al final."""
        return self._nombre.casefold() == nombre.strip().casefold()

    @staticmethod
    def _validar_texto_obligatorio(valor: str, campo: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"El campo '{campo}' es obligatorio y no puede estar vacío.")
        return valor.strip()

    @staticmethod
    def _validar_entero_minimo(valor: int, campo: str, minimo: int) -> int:
        # bool es subclase de int y no representa una cantidad.
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < minimo:
            raise ValueError(
                f"El campo '{campo}' debe ser un número entero mayor o igual que {minimo}."
            )
        return valor
