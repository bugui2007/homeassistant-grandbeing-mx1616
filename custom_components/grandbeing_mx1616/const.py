"""Constantes para la matriz de video Grandbeing MX1616."""

from typing import Final

DOMAIN: Final = "grandbeing_mx1616"
DEFAULT_HOST: Final = "192.168.80.3"

# Mapeo de las 9 entradas activas: Nombre amigable -> Puerto IN (1-16)
INPUTS: Final[dict[str, int]] = {
    "DTVGeneral": 2,
    "DTVLiving": 3,
    "DTVCocina": 4,
    "DTVSpaGym": 9,
    "DTVSuite": 10,
    "NAS QNAP": 11,
    "Nvidia Shield": 12,
    "Blu-Ray Samsung": 14,
    "Apple TV": 16,
}

# Mapeo inverso rápido: Puerto IN -> Nombre amigable
INPUT_BY_PORT: Final[dict[int, str]] = {port: name for name, port in INPUTS.items()}

# Mapeo de las 11 salidas activas + salida global (0): Puerto OUT -> Nombre
OUTPUTS: Final[dict[int, str]] = {
    0: "Todos los TVs",
    2: "TVSpaGym",
    3: "TVLiving",
    4: "TVCocina",
    5: "TVPlayroom",
    6: "TVGaleria",
    7: "TVHuesped",
    8: "TVServicio",
    9: "TVJacuzzi",
    11: "TVSuite",
    13: "TVDormitorio2",
    16: "TVDormitorio1",
}
