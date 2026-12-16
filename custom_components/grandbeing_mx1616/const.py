"""Constantes y helpers de dispositivos para la matriz de video Grandbeing MX1616."""

from typing import Final

from homeassistant.helpers.device_registry import DeviceInfo

DOMAIN: Final = "grandbeing_mx1616"
DEFAULT_HOST: Final = "192.168.80.3"

# 16 Entradas físicas independientes (IN 1-16): Nombre -> Puerto IN
INPUTS: Final[dict[str, int]] = {
    "Entrada 1": 1,
    "DTVGeneral": 2,
    "DTVLiving": 3,
    "DTVCocina": 4,
    "Entrada 5": 5,
    "Entrada 6": 6,
    "Entrada 7": 7,
    "Entrada 8": 8,
    "DTVSpaGym": 9,
    "DTVSuite": 10,
    "NAS QNAP": 11,
    "Nvidia Shield": 12,
    "Entrada 13": 13,
    "Blu-Ray Samsung": 14,
    "Entrada 15": 15,
    "Apple TV": 16,
}

# Mapeo inverso rápido: Puerto IN -> Nombre
INPUT_BY_PORT: Final[dict[int, str]] = {port: name for name, port in INPUTS.items()}

# 16 Salidas físicas independientes (OUT 1-16) + Salida global (0): Puerto OUT -> Nombre
OUTPUTS: Final[dict[int, str]] = {
    0: "Todos los TVs",
    1: "Salida 1",
    2: "TVSpaGym",
    3: "TVLiving",
    4: "TVCocina",
    5: "TVPlayroom",
    6: "TVGaleria",
    7: "TVHuesped",
    8: "TVServicio",
    9: "TVJacuzzi",
    10: "Salida 10",
    11: "TVSuite",
    12: "Salida 12",
    13: "TVDormitorio2",
    14: "Salida 14",
    15: "Salida 15",
    16: "TVDormitorio1",
}


def get_hub_device_info(entry_id: str, host: str) -> DeviceInfo:
    """Devuelve la información del dispositivo principal (Hub) de la matriz."""
    return DeviceInfo(
        identifiers={(DOMAIN, entry_id)},
        name="Grandbeing MX1616",
        manufacturer="Grandbeing",
        model="MX1616 16x16 HDMI Matrix",
        configuration_url=f"http://{host}",
    )


def get_output_device_info(
    entry_id: str, host: str, out_port: int, out_name: str
) -> DeviceInfo:
    """Sub-dispositivo independiente para cada Salida (1-16) o el Hub (0)."""
    if out_port == 0:
        return get_hub_device_info(entry_id, host)

    return DeviceInfo(
        identifiers={(DOMAIN, f"{entry_id}_out_{out_port}")},
        name=out_name,
        manufacturer="Grandbeing",
        model="MX1616 Salida HDMI",
        via_device=(DOMAIN, entry_id),
    )


def get_input_device_info(
    entry_id: str, in_port: int, in_name: str
) -> DeviceInfo:
    """Sub-dispositivo independiente para cada Entrada (1-16)."""
    return DeviceInfo(
        identifiers={(DOMAIN, f"{entry_id}_in_{in_port}")},
        name=in_name,
        manufacturer="Grandbeing",
        model="MX1616 Entrada HDMI",
        via_device=(DOMAIN, entry_id),
    )
