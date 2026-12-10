"""Simulador del dron para el interprete de AERIX.

Modela los subsistemas exigidos por la Actividad III: propulsion, IMU/GNSS,
telemetria energetica y deteccion de obstaculos. El comportamiento es
determinista para que los escenarios sean reproducibles.
"""

from __future__ import annotations

import math


class SimuladorDron:
    """Estado fisico simulado de un dron cuadricoptero."""

    TEMPERATURA_AMBIENTE = 30.0
    CALOR_POR_SEGUNDO = 0.8
    COSTO_POR_METRO = 0.15
    COSTO_POR_SEGUNDO = 3.0
    VELOCIDAD_MAXIMA = 6.0
    VELOCIDAD_RETORNO = 8.0
    FRENADO_POR_SEGUNDO = 3.0

    def __init__(self) -> None:
        # Posicion y actitud
        self.x = 0.0
        self.y = 0.0
        self.z = 0.0
        self.yaw = 0.0
        self.velocidad = 0.0

        # Energia
        self.bateria = 100.0
        self.temperatura = self.TEMPERATURA_AMBIENTE
        self.tiempo = 0.0

        # Estado operativo
        self.armado = False
        self.carga_liberada = False
        self.modo_rtl = False

        # Registro
        self.bitacora: list[str] = []
        self.historial: list[dict] = []

        # Entorno: columnas de obstaculos (x, y, z del centro)
        self.obstaculos = [(30.0, 0.0, 12.0), (50.0, 0.0, 16.0)]

        self._registrar_punto()

    # ------------------------------------------------------------------
    # Utilidades internas
    # ------------------------------------------------------------------
    def _registrar_punto(self) -> None:
        self.historial.append(
            {
                "t": round(self.tiempo, 2),
                "x": round(self.x, 2),
                "y": round(self.y, 2),
                "z": round(self.z, 2),
                "bateria": round(self.bateria, 2),
                "temperatura": round(self.temperatura, 2),
            }
        )

    def _consumir(self, porcentaje: float) -> None:
        self.bateria = max(0.0, self.bateria - porcentaje)

    def _anotar(self, texto: str) -> None:
        self.bitacora.append(texto)

    # ------------------------------------------------------------------
    # Acciones de vuelo
    # ------------------------------------------------------------------
    def armar_motores(self) -> None:
        if self.armado:
            raise RuntimeError("los motores ya estan armados")
        self.armado = True
        self._consumir(0.5)
        self._anotar("motores armados")
        self._registrar_punto()

    def desarmar_motores(self) -> None:
        if not self.armado:
            raise RuntimeError("los motores ya estan desarmados")
        if self.z > 0.0:
            raise RuntimeError("no se puede desarmar en vuelo (altitud > 0)")
        self.armado = False
        self._anotar("motores desarmados")
        self._registrar_punto()

    def despegar(self, altitud: float) -> None:
        if not self.armado:
            raise RuntimeError("despegue sin motores armados")
        if altitud <= 0.0:
            raise RuntimeError("la altitud de despegue debe ser mayor que cero")
        ascenso = abs(altitud - self.z)
        self._consumir(1.0 + ascenso)
        self.z = altitud
        self.velocidad = 0.0
        self._anotar(f"altitud {altitud:.2f} m")
        self._registrar_punto()

    def aterrizar_seguro(self) -> None:
        if not self.armado:
            raise RuntimeError("aterrizaje sin motores armados")
        self._consumir(2.0)
        self.z = 0.0
        self.velocidad = 0.0
        self.modo_rtl = False
        self._anotar("aterrizaje seguro")
        self._registrar_punto()

    def mover_a(self, x: float, y: float, z: float) -> None:
        if not self.armado:
            raise RuntimeError("desplazamiento sin motores armados")
        if z <= 0.0:
            raise RuntimeError("mover_a requiere una altitud mayor que cero")

        distancia = math.dist((self.x, self.y, self.z), (x, y, z))
        self._consumir(self.COSTO_POR_METRO * distancia)
        self.x, self.y, self.z = x, y, z
        self.velocidad = min(self.VELOCIDAD_MAXIMA, distancia)
        self._anotar(f"posicion ({x:.2f}, {y:.2f}, {z:.2f})")
        self._registrar_punto()

    def girar_a(self, grados: float) -> None:
        if not self.armado:
            raise RuntimeError("giro sin motores armados")
        self._consumir(0.2)
        self.yaw = grados % 360.0
        self._anotar(f"yaw {self.yaw:.1f} grados")
        self._registrar_punto()

    def mantener_posicion(self) -> None:
        if not self.armado:
            raise RuntimeError("posicion sostenida sin motores armados")
        self._consumir(0.3)
        self.velocidad = 0.0
        self._registrar_punto()

    def activar_retorno_base(self) -> None:
        if not self.armado:
            raise RuntimeError("retorno a base sin motores armados")
        self._consumir(0.5)
        self.modo_rtl = True
        self._anotar("retorno a base activado")
        self._registrar_punto()

    def liberar_carga(self) -> None:
        if not self.armado:
            raise RuntimeError("liberacion de carga sin motores armados")
        if self.z <= 0.0:
            raise RuntimeError("liberacion de carga en tierra")
        if self.carga_liberada:
            raise RuntimeError("la carga ya fue liberada")
        self._consumir(1.0)
        self.carga_liberada = True
        self._anotar("carga util liberada")
        self._registrar_punto()

    def esperar(self, segundos: float) -> None:
        if segundos < 0.0:
            raise RuntimeError("el tiempo de espera no puede ser negativo")

        self.tiempo += segundos
        self.temperatura = (
            self.TEMPERATURA_AMBIENTE + self.CALOR_POR_SEGUNDO * self.tiempo
        )
        self.velocidad = max(0.0, self.velocidad - self.FRENADO_POR_SEGUNDO * segundos)

        distancia = 0.0
        if self.modo_rtl and self.z > 0.0:
            distancia = self.VELOCIDAD_RETORNO * segundos
            pendiente = math.hypot(self.x, self.y)
            if pendiente > 0.0:
                avance = min(distancia, pendiente)
                factor = avance / pendiente
                self.x -= self.x * factor
                self.y -= self.y * factor
                distancia = avance

        self._consumir(self.COSTO_POR_SEGUNDO * segundos + self.COSTO_POR_METRO * distancia)
        self._registrar_punto()

    def registrar_evento(self, texto: str) -> None:
        self._anotar(texto)

    # ------------------------------------------------------------------
    # Sensores
    # ------------------------------------------------------------------
    def distancia_obstaculo(self) -> float:
        if not self.obstaculos:
            return 999.0
        return min(
            math.dist((self.x, self.y, self.z), obstaculo)
            for obstaculo in self.obstaculos
        )

    def leer(self, nombre: str) -> tuple[str, float | int | str | bool, str | None]:
        """Devuelve (tipo, valor, unidad) para el nombre de sensor indicado."""
        if nombre == "leer_altitud":
            return ("numero", self.z, "m")
        if nombre == "leer_bateria":
            return ("numero", self.bateria, "%")
        if nombre == "distancia_obstaculo":
            return ("numero", self.distancia_obstaculo(), "m")
        if nombre == "leer_orientacion":
            return ("numero", self.yaw, None)
        if nombre == "leer_velocidad":
            return ("numero", self.velocidad, "m/s")
        if nombre == "leer_temperatura":
            return ("numero", self.temperatura, "°C")
        if nombre == "leer_x":
            return ("numero", self.x, "m")
        if nombre == "leer_y":
            return ("numero", self.y, "m")
        raise RuntimeError(f"sensor desconocido '{nombre}'")

    # ------------------------------------------------------------------
    # Reporte
    # ------------------------------------------------------------------
    def estado_final(self) -> dict:
        return {
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "z": round(self.z, 2),
            "yaw": round(self.yaw, 2),
            "bateria": round(self.bateria, 2),
            "temperatura": round(self.temperatura, 2),
            "tiempo": round(self.tiempo, 2),
            "armado": self.armado,
            "carga_liberada": self.carga_liberada,
        }
