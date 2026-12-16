# Grandbeing MX1616 Video Matrix para Home Assistant

Integración personalizada para controlar de forma 100 % local la matriz de video HDMI **Grandbeing MX1616 (16x16)** en Home Assistant, con sincronización en tiempo real sin polling periódico.

## Características principales
- **Sincronización instantánea sin polling (`local_push`):** Cada comando HTTP (`GET /get_data?type=port&cmd=o<OUT>:<IN>`) analiza la respuesta HTML real de la matriz (`OutputX->InputY`) y actualiza simultáneamente el estado de las 11 salidas.
- **Control por voz y dashboards (`media_player`):** Crea una entidad `media_player` de tipo TV por cada televisor y una salida global (`Todos los TVs`), compatible con Assist, Google Home y Alexa.
- **Selectores técnicos (`select`):** Entidades de configuración ideales para escenas y automatizaciones.
- **Botón de sincronización bajo demanda (`button`):** Consulta `GET /get_data?type=port` para leer el estado físico actual sin alterar ningún televisor.
- **Diagnóstico integrado (`sensor`):** Estado de conexión, último comando ejecutado y resumen de salidas mapeadas.

## Estructura del repositorio
```text
homeassistant-grandbeing-mx1616/
├── custom_components/
│   └── grandbeing_mx1616/
│       ├── translations/
│       │   ├── en.json
│       │   └── es.json
│       ├── __init__.py
│       ├── button.py
│       ├── config_flow.py
│       ├── const.py
│       ├── coordinator.py
│       ├── manifest.json
│       ├── media_player.py
│       ├── select.py
│       └── sensor.py
├── .gitignore
├── hacs.json
└── README.md
```

## Instalación mediante HACS (Repositorio personalizado)
1. Abre **HACS** en tu Home Assistant → menú superior derecho (tres puntos) → **Repositorios personalizados**.
2. Pega la URL: `https://github.com`
3. Selecciona la categoría **Integración** y haz clic en **Añadir**.
4. Busca **Grandbeing MX1616 Video Matrix**, instálalo y reinicia Home Assistant.
5. Ve a **Ajustes → Dispositivos y servicios → + Añadir integración**, busca **Grandbeing MX1616** e ingresa la IP de tu matriz (por defecto `192.168.80.3`).
