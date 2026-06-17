# Mini ERP / Mini SAP en Python + Streamlit

Sistema académico y funcional para gestión de clientes, pedidos, diseño, producción, inventario, costos, ventas, equipos, mantenimiento, KPI y reportes.

## Instalación

1. Instalar Python 3.10 o superior.
2. Abrir una terminal dentro de esta carpeta.
3. Instalar dependencias:

```bash
pip install -r requirements.txt
```

4. Ejecutar la aplicación:

```bash
streamlit run app.py
```

## Uso desde celular

1. El computador y el celular deben estar conectados a la misma red WiFi.
2. Ejecutar:

```bash
streamlit run app.py --server.address 0.0.0.0
```

3. Streamlit mostrará una URL de red tipo `http://192.168.x.x:8501`.
4. Abrir esa dirección desde el navegador del celular.

## Módulos incluidos

- Dashboard principal.
- Clientes.
- Pedidos.
- Diseño y personalización.
- Producción.
- Inventario.
- Costos.
- Ventas.
- Equipos y mantenimiento.
- KPI.
- Reportes y exportación.

## Base de datos

La base SQLite se crea automáticamente en:

`data/mini_erp_sap.db`

Incluye datos de ejemplo la primera vez que se ejecuta.

## Nota

Este sistema queda preparado como base para futuras mejoras: facturación, tienda online, WhatsApp Business, CRM, inteligencia artificial, IoT e Industria 4.0.
