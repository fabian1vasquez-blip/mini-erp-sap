# Mini ERP / Mini SAP - Streamlit + SQLite
# Proyecto base para emprendimientos productivos, DTF, sublimación, inventario y mantenimiento.

import sqlite3
from pathlib import Path
from datetime import date, datetime, timedelta
import io

import pandas as pd
import plotly.express as px
import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = BASE_DIR / "exports"
UPLOAD_DIR = BASE_DIR / "uploads"
DB_PATH = DATA_DIR / "mini_erp_sap.db"

DATA_DIR.mkdir(exist_ok=True)
EXPORT_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="Mini ERP / Mini SAP",
    page_icon="🧩",
    layout="wide",
)

# -----------------------------
# ESTILOS DE INTERFAZ
# -----------------------------
st.markdown(
    """
    <style>
    .main {background-color:#f7f9fc;}
    .block-container {padding-top:1.5rem;}
    .metric-card {
        background:white;
        border-radius:16px;
        padding:18px;
        box-shadow:0 2px 10px rgba(0,0,0,0.06);
        border:1px solid #edf0f5;
    }
    h1, h2, h3 {color:#1f2937;}
    .small-note {color:#6b7280;font-size:0.9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# BASE DE DATOS
# -----------------------------
def conectar():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def ejecutar(sql, params=()):
    with conectar() as conn:
        conn.execute(sql, params)
        conn.commit()


def consultar(sql, params=()):
    with conectar() as conn:
        return pd.read_sql_query(sql, conn, params=params)


def crear_tablas():
    with conectar() as conn:
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS clientes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT,
            correo TEXT,
            direccion TEXT,
            tipo_cliente TEXT,
            fecha_registro TEXT
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS pedidos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            fecha TEXT,
            fecha_comprometida TEXT,
            estado TEXT,
            descripcion TEXT,
            FOREIGN KEY(cliente_id) REFERENCES clientes(id)
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS disenos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER,
            posee_diseno TEXT,
            requiere_apoyo TEXT,
            adaptacion_imagenes TEXT,
            conversion_formatos TEXT,
            asesoria_impresion TEXT,
            preparacion_dtf TEXT,
            observaciones TEXT,
            archivo TEXT,
            FOREIGN KEY(pedido_id) REFERENCES pedidos(id)
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS produccion(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER,
            tipo_trabajo TEXT,
            cantidad INTEGER,
            tiempo_horas REAL,
            responsable TEXT,
            estado TEXT,
            FOREIGN KEY(pedido_id) REFERENCES pedidos(id)
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS inventario(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            insumo TEXT,
            categoria TEXT,
            stock_actual REAL,
            stock_minimo REAL,
            unidad TEXT,
            proveedor TEXT,
            fecha_actualizacion TEXT
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS costos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            categoria TEXT,
            tipo_costo TEXT,
            descripcion TEXT,
            monto REAL,
            clasificacion TEXT
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS ventas(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            cliente_id INTEGER,
            producto TEXT,
            cantidad INTEGER,
            precio_unitario REAL,
            descuento REAL,
            costo_total REAL,
            venta_total REAL,
            utilidad REAL,
            FOREIGN KEY(cliente_id) REFERENCES clientes(id)
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS equipos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            tipo TEXT,
            estado_operativo TEXT,
            ultimo_mantenimiento TEXT,
            proximo_mantenimiento TEXT,
            fallas INTEGER,
            horas_disponibles REAL,
            horas_detencion REAL
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS mantenimiento(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipo_id INTEGER,
            fecha TEXT,
            tipo TEXT,
            descripcion TEXT,
            responsable TEXT,
            estado TEXT,
            FOREIGN KEY(equipo_id) REFERENCES equipos(id)
        )""")
        conn.commit()


def insertar_datos_ejemplo():
    clientes = consultar("SELECT COUNT(*) AS n FROM clientes").iloc[0]["n"]
    if clientes > 0:
        return
    hoy = date.today()
    ejecutar("INSERT INTO clientes(nombre, telefono, correo, direccion, tipo_cliente, fecha_registro) VALUES(?,?,?,?,?,?)",
             ("Colegio Norte", "+56911112222", "contacto@colegio.cl", "Antofagasta", "Colegio", str(hoy)))
    ejecutar("INSERT INTO clientes(nombre, telefono, correo, direccion, tipo_cliente, fecha_registro) VALUES(?,?,?,?,?,?)",
             ("Cliente Particular", "+56933334444", "cliente@mail.com", "Antofagasta", "Particular", str(hoy)))
    for insumo, cat, stock, minimo, unidad in [
        ("Tinta blanca DTF", "Tintas", 1.5, 2, "litros"),
        ("Film DTF", "Film", 80, 50, "metros"),
        ("Polvo DTF", "Insumos", 3, 2, "kg"),
        ("Poleras algodón", "Textil", 25, 20, "unidades"),
        ("Tazones blancos", "Merchandising", 12, 24, "unidades"),
    ]:
        ejecutar("INSERT INTO inventario(insumo,categoria,stock_actual,stock_minimo,unidad,proveedor,fecha_actualizacion) VALUES(?,?,?,?,?,?,?)",
                 (insumo, cat, stock, minimo, unidad, "Proveedor local", str(hoy)))
    for equipo, tipo, estado in [
        ("Impresora DTF", "Producción", "Operativo"),
        ("Plotter de corte", "Producción", "Operativo"),
        ("Prensa térmica", "Producción", "Operativo"),
    ]:
        ejecutar("INSERT INTO equipos(nombre,tipo,estado_operativo,ultimo_mantenimiento,proximo_mantenimiento,fallas,horas_disponibles,horas_detencion) VALUES(?,?,?,?,?,?,?,?)",
                 (equipo, tipo, estado, str(hoy - timedelta(days=20)), str(hoy + timedelta(days=10)), 1, 720, 8))
    ejecutar("INSERT INTO pedidos(cliente_id,fecha,fecha_comprometida,estado,descripcion) VALUES(?,?,?,?,?)",
             (1, str(hoy), str(hoy + timedelta(days=5)), "Producción", "Poleras personalizadas para curso"))
    ejecutar("INSERT INTO ventas(fecha,cliente_id,producto,cantidad,precio_unitario,descuento,costo_total,venta_total,utilidad) VALUES(?,?,?,?,?,?,?,?,?)",
             (str(hoy), 1, "Polera DTF personalizada", 10, 8500, 5000, 42000, 80000, 38000))
    ejecutar("INSERT INTO costos(fecha,categoria,tipo_costo,descripcion,monto,clasificacion) VALUES(?,?,?,?,?,?)",
             (str(hoy), "Insumos", "Variable", "Compra de film DTF", 25000, "Emprendimiento"))

crear_tablas()
insertar_datos_ejemplo()

# -----------------------------
# FUNCIONES GENERALES
# -----------------------------
def obtener_clientes_dict():
    df = consultar("SELECT id, nombre FROM clientes ORDER BY nombre")
    return {f"{row.nombre} (ID {row.id})": int(row.id) for _, row in df.iterrows()}


def obtener_pedidos_dict():
    df = consultar("SELECT id, descripcion FROM pedidos ORDER BY id DESC")
    return {f"Pedido {row.id} - {row.descripcion}": int(row.id) for _, row in df.iterrows()}


def exportar_excel(df, nombre):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Reporte")
    st.download_button("Descargar Excel", buffer.getvalue(), file_name=f"{nombre}.xlsx")


def exportar_csv(df, nombre):
    st.download_button("Descargar CSV", df.to_csv(index=False).encode("utf-8"), file_name=f"{nombre}.csv")


def exportar_pdf(df, titulo):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(titulo)
    width, height = letter
    y = height - 50
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(40, y, titulo)
    y -= 30
    pdf.setFont("Helvetica", 8)
    cols = list(df.columns)[:5]
    pdf.drawString(40, y, " | ".join(cols))
    y -= 15
    for _, row in df.head(35).iterrows():
        texto = " | ".join(str(row[col])[:20] for col in cols)
        pdf.drawString(40, y, texto)
        y -= 13
        if y < 50:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 8)
    pdf.save()
    st.download_button("Descargar PDF", buffer.getvalue(), file_name=f"{titulo}.pdf")


def mostrar_tabla_con_acciones(tabla):
    df = consultar(f"SELECT * FROM {tabla}")
    st.dataframe(df, use_container_width=True)
    return df

# -----------------------------
# MENÚ
# -----------------------------
st.sidebar.title("🧩 Mini ERP / Mini SAP")
st.sidebar.caption("Gestión productiva + mantenimiento")
menu = st.sidebar.radio(
    "Menú principal",
    [
        "Dashboard",
        "Clientes",
        "Pedidos",
        "Diseño y personalización",
        "Producción",
        "Inventario",
        "Costos",
        "Ventas",
        "Equipos y mantenimiento",
        "KPI",
        "Reportes",
        "Manual rápido",
    ],
)

# -----------------------------
# DASHBOARD
# -----------------------------
if menu == "Dashboard":
    st.title("Dashboard principal")
    ventas = consultar("SELECT * FROM ventas")
    pedidos = consultar("SELECT * FROM pedidos")
    clientes = consultar("SELECT * FROM clientes")
    inventario = consultar("SELECT * FROM inventario")
    equipos = consultar("SELECT * FROM equipos")

    ventas_mes = ventas["venta_total"].sum() if not ventas.empty else 0
    utilidad = ventas["utilidad"].sum() if not ventas.empty else 0
    pendientes = pedidos[pedidos["estado"].isin(["Cotización", "Diseño", "Producción"])] ["id"].count() if not pedidos.empty else 0
    terminados = pedidos[pedidos["estado"].isin(["Terminado", "Entregado"])] ["id"].count() if not pedidos.empty else 0
    equipos_ok = equipos[equipos["estado_operativo"] == "Operativo"]["id"].count() if not equipos.empty else 0
    alertas = inventario[inventario["stock_actual"] <= inventario["stock_minimo"]]["id"].count() if not inventario.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ventas", f"${ventas_mes:,.0f}")
    c2.metric("Utilidad", f"${utilidad:,.0f}")
    c3.metric("Pedidos pendientes", int(pendientes))
    c4.metric("Alertas inventario", int(alertas))

    c5, c6, c7 = st.columns(3)
    c5.metric("Pedidos terminados", int(terminados))
    c6.metric("Clientes activos", len(clientes))
    c7.metric("Equipos operativos", int(equipos_ok))

    st.subheader("Gráficos de gestión")
    if not ventas.empty:
        fig = px.bar(ventas, x="producto", y="venta_total", title="Ventas por producto")
        st.plotly_chart(fig, use_container_width=True)
    if not pedidos.empty:
        fig2 = px.pie(pedidos, names="estado", title="Estado de pedidos")
        st.plotly_chart(fig2, use_container_width=True)
    if not inventario.empty:
        fig3 = px.bar(inventario, x="insumo", y=["stock_actual", "stock_minimo"], barmode="group", title="Control de stock")
        st.plotly_chart(fig3, use_container_width=True)

# -----------------------------
# CLIENTES
# -----------------------------
elif menu == "Clientes":
    st.title("Módulo de clientes")
    with st.form("form_cliente"):
        st.subheader("Registrar cliente")
        nombre = st.text_input("Nombre")
        telefono = st.text_input("Teléfono")
        correo = st.text_input("Correo")
        direccion = st.text_input("Dirección")
        tipo = st.selectbox("Tipo de cliente", ["Particular", "Colegio", "Empresa", "Institución"])
        if st.form_submit_button("Guardar cliente") and nombre:
            ejecutar("INSERT INTO clientes(nombre,telefono,correo,direccion,tipo_cliente,fecha_registro) VALUES(?,?,?,?,?,?)",
                     (nombre, telefono, correo, direccion, tipo, str(date.today())))
            st.success("Cliente guardado correctamente")
    df = mostrar_tabla_con_acciones("clientes")
    with st.expander("Editar o eliminar cliente"):
        if not df.empty:
            id_sel = st.number_input("ID del cliente", min_value=1, step=1)
            nuevo_nombre = st.text_input("Nuevo nombre")
            col1, col2 = st.columns(2)
            if col1.button("Actualizar nombre") and nuevo_nombre:
                ejecutar("UPDATE clientes SET nombre=? WHERE id=?", (nuevo_nombre, id_sel))
                st.success("Cliente actualizado")
            if col2.button("Eliminar cliente"):
                ejecutar("DELETE FROM clientes WHERE id=?", (id_sel,))
                st.warning("Cliente eliminado")

# -----------------------------
# PEDIDOS
# -----------------------------
elif menu == "Pedidos":
    st.title("Módulo de pedidos")
    clientes_dict = obtener_clientes_dict()
    with st.form("form_pedido"):
        cliente_label = st.selectbox("Cliente", list(clientes_dict.keys()) if clientes_dict else [])
        fecha = st.date_input("Fecha", date.today())
        fecha_comp = st.date_input("Fecha comprometida", date.today() + timedelta(days=5))
        estado = st.selectbox("Estado", ["Cotización", "Diseño", "Producción", "Terminado", "Entregado"])
        descripcion = st.text_area("Descripción del pedido")
        if st.form_submit_button("Crear pedido") and clientes_dict:
            ejecutar("INSERT INTO pedidos(cliente_id,fecha,fecha_comprometida,estado,descripcion) VALUES(?,?,?,?,?)",
                     (clientes_dict[cliente_label], str(fecha), str(fecha_comp), estado, descripcion))
            st.success("Pedido creado")
    df = consultar("SELECT p.*, c.nombre AS cliente FROM pedidos p LEFT JOIN clientes c ON p.cliente_id=c.id ORDER BY p.id DESC")
    st.dataframe(df, use_container_width=True)

# -----------------------------
# DISEÑO
# -----------------------------
elif menu == "Diseño y personalización":
    st.title("Diseño y personalización")
    st.info("Este módulo refleja la innovación: apoyar al cliente que no domina formatos de impresión.")
    pedidos_dict = obtener_pedidos_dict()
    with st.form("form_diseno"):
        pedido_label = st.selectbox("Pedido", list(pedidos_dict.keys()) if pedidos_dict else [])
        posee = st.radio("¿Cliente posee diseño propio?", ["Sí", "No"])
        apoyo = st.radio("¿Cliente requiere apoyo en diseño?", ["Sí", "No"])
        adapt = st.checkbox("Adaptación de imágenes")
        conv = st.checkbox("Conversión de formatos")
        asesoria = st.checkbox("Asesoría de impresión")
        prep = st.checkbox("Preparación de archivos para DTF")
        obs = st.text_area("Observaciones")
        archivo = st.file_uploader("Adjuntar archivo de diseño")
        if st.form_submit_button("Guardar registro") and pedidos_dict:
            archivo_nombre = ""
            if archivo:
                archivo_nombre = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{archivo.name}"
                (UPLOAD_DIR / archivo_nombre).write_bytes(archivo.getbuffer())
            ejecutar("""INSERT INTO disenos(pedido_id,posee_diseno,requiere_apoyo,adaptacion_imagenes,conversion_formatos,asesoria_impresion,preparacion_dtf,observaciones,archivo)
                      VALUES(?,?,?,?,?,?,?,?,?)""",
                     (pedidos_dict[pedido_label], posee, apoyo, str(adapt), str(conv), str(asesoria), str(prep), obs, archivo_nombre))
            st.success("Diseño registrado")
    mostrar_tabla_con_acciones("disenos")

# -----------------------------
# PRODUCCIÓN
# -----------------------------
elif menu == "Producción":
    st.title("Módulo de producción")
    pedidos_dict = obtener_pedidos_dict()
    with st.form("form_prod"):
        pedido_label = st.selectbox("Pedido", list(pedidos_dict.keys()) if pedidos_dict else [])
        tipo = st.selectbox("Tipo de trabajo", ["DTF", "Sublimación", "Vinilo textil", "Tazones", "Merchandising"])
        cantidad = st.number_input("Cantidad", min_value=1, step=1)
        tiempo = st.number_input("Tiempo de producción en horas", min_value=0.0, step=0.5)
        resp = st.text_input("Responsable")
        estado = st.selectbox("Estado", ["Pendiente", "En proceso", "Terminado"])
        if st.form_submit_button("Guardar producción") and pedidos_dict:
            ejecutar("INSERT INTO produccion(pedido_id,tipo_trabajo,cantidad,tiempo_horas,responsable,estado) VALUES(?,?,?,?,?,?)",
                     (pedidos_dict[pedido_label], tipo, cantidad, tiempo, resp, estado))
            st.success("Producción registrada")
    mostrar_tabla_con_acciones("produccion")

# -----------------------------
# INVENTARIO
# -----------------------------
elif menu == "Inventario":
    st.title("Módulo de inventario")
    with st.form("form_inv"):
        insumo = st.text_input("Insumo")
        cat = st.selectbox("Categoría", ["Tintas", "Polvo DTF", "Film", "Vinilos", "Textil", "Tazones", "Insumos varios"])
        stock = st.number_input("Stock actual", min_value=0.0, step=1.0)
        minimo = st.number_input("Stock mínimo", min_value=0.0, step=1.0)
        unidad = st.text_input("Unidad", value="unidades")
        proveedor = st.text_input("Proveedor")
        if st.form_submit_button("Guardar insumo") and insumo:
            ejecutar("INSERT INTO inventario(insumo,categoria,stock_actual,stock_minimo,unidad,proveedor,fecha_actualizacion) VALUES(?,?,?,?,?,?,?)",
                     (insumo, cat, stock, minimo, unidad, proveedor, str(date.today())))
            st.success("Insumo guardado")
    df = mostrar_tabla_con_acciones("inventario")
    if not df.empty:
        criticos = df[df["stock_actual"] <= df["stock_minimo"]]
        if not criticos.empty:
            st.error("Alertas de stock bajo o crítico")
            st.dataframe(criticos, use_container_width=True)

# -----------------------------
# COSTOS
# -----------------------------
elif menu == "Costos":
    st.title("Módulo de costos")
    st.warning("Separar costos personales/familiares de costos del emprendimiento es obligatorio para la evaluación.")
    with st.form("form_costos"):
        fecha = st.date_input("Fecha", date.today())
        categoria = st.selectbox("Categoría", ["Costos fijos", "Costos variables", "Insumos", "Electricidad", "Mantención", "Marketing", "Otros"])
        tipo = st.selectbox("Tipo de costo", ["Fijo", "Variable"])
        desc = st.text_area("Descripción")
        monto = st.number_input("Monto", min_value=0.0, step=1000.0)
        clas = st.selectbox("Clasificación", ["Emprendimiento", "Personal/Familiar"])
        if st.form_submit_button("Guardar costo"):
            ejecutar("INSERT INTO costos(fecha,categoria,tipo_costo,descripcion,monto,clasificacion) VALUES(?,?,?,?,?,?)",
                     (str(fecha), categoria, tipo, desc, monto, clas))
            st.success("Costo registrado")
    df = mostrar_tabla_con_acciones("costos")
    if not df.empty:
        fig = px.pie(df, names="clasificacion", values="monto", title="Separación de costos")
        st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# VENTAS
# -----------------------------
elif menu == "Ventas":
    st.title("Módulo de ventas")
    clientes_dict = obtener_clientes_dict()
    with st.form("form_venta"):
        fecha = st.date_input("Fecha", date.today())
        cliente_label = st.selectbox("Cliente", list(clientes_dict.keys()) if clientes_dict else [])
        producto = st.text_input("Producto vendido")
        cantidad = st.number_input("Cantidad", min_value=1, step=1)
        precio = st.number_input("Precio unitario", min_value=0.0, step=500.0)
        descuento = st.number_input("Descuento", min_value=0.0, step=500.0)
        costo = st.number_input("Costo total", min_value=0.0, step=500.0)
        venta_total = cantidad * precio - descuento
        utilidad = venta_total - costo
        st.write(f"Venta total: ${venta_total:,.0f} | Utilidad: ${utilidad:,.0f}")
        if st.form_submit_button("Guardar venta") and clientes_dict:
            ejecutar("INSERT INTO ventas(fecha,cliente_id,producto,cantidad,precio_unitario,descuento,costo_total,venta_total,utilidad) VALUES(?,?,?,?,?,?,?,?,?)",
                     (str(fecha), clientes_dict[cliente_label], producto, cantidad, precio, descuento, costo, venta_total, utilidad))
            st.success("Venta registrada")
    df = consultar("SELECT v.*, c.nombre AS cliente FROM ventas v LEFT JOIN clientes c ON v.cliente_id=c.id ORDER BY v.id DESC")
    st.dataframe(df, use_container_width=True)

# -----------------------------
# EQUIPOS Y MANTENIMIENTO
# -----------------------------
elif menu == "Equipos y mantenimiento":
    st.title("Equipos y mantenimiento")
    tab1, tab2 = st.tabs(["Equipos", "Órdenes / historial"])
    with tab1:
        with st.form("form_equipo"):
            nombre = st.text_input("Nombre del equipo")
            tipo = st.text_input("Tipo")
            estado = st.selectbox("Estado operativo", ["Operativo", "En mantenimiento", "Fuera de servicio"])
            ult = st.date_input("Último mantenimiento", date.today() - timedelta(days=30))
            prox = st.date_input("Próximo mantenimiento", date.today() + timedelta(days=30))
            fallas = st.number_input("Historial de fallas", min_value=0, step=1)
            hd = st.number_input("Horas disponibles", min_value=0.0, value=720.0)
            hdet = st.number_input("Horas de detención", min_value=0.0, value=0.0)
            if st.form_submit_button("Guardar equipo") and nombre:
                ejecutar("INSERT INTO equipos(nombre,tipo,estado_operativo,ultimo_mantenimiento,proximo_mantenimiento,fallas,horas_disponibles,horas_detencion) VALUES(?,?,?,?,?,?,?,?)",
                         (nombre, tipo, estado, str(ult), str(prox), fallas, hd, hdet))
                st.success("Equipo registrado")
        df = mostrar_tabla_con_acciones("equipos")
        if not df.empty:
            df["disponibilidad_%"] = ((df["horas_disponibles"] - df["horas_detencion"]) / df["horas_disponibles"] * 100).round(2)
            st.dataframe(df[["nombre", "estado_operativo", "disponibilidad_%", "proximo_mantenimiento"]], use_container_width=True)
    with tab2:
        equipos = consultar("SELECT id, nombre FROM equipos")
        equipos_dict = {f"{r.nombre} (ID {r.id})": int(r.id) for _, r in equipos.iterrows()}
        with st.form("form_mant"):
            equipo_label = st.selectbox("Equipo", list(equipos_dict.keys()) if equipos_dict else [])
            fecha = st.date_input("Fecha", date.today())
            tipo = st.selectbox("Tipo", ["Preventivo", "Correctivo", "Predictivo", "Inspección"])
            desc = st.text_area("Descripción")
            resp = st.text_input("Responsable")
            estado = st.selectbox("Estado", ["Planificado", "En ejecución", "Cerrado"])
            if st.form_submit_button("Guardar mantenimiento") and equipos_dict:
                ejecutar("INSERT INTO mantenimiento(equipo_id,fecha,tipo,descripcion,responsable,estado) VALUES(?,?,?,?,?,?)",
                         (equipos_dict[equipo_label], str(fecha), tipo, desc, resp, estado))
                st.success("Mantenimiento registrado")
        dfm = consultar("SELECT m.*, e.nombre AS equipo FROM mantenimiento m LEFT JOIN equipos e ON m.equipo_id=e.id ORDER BY m.id DESC")
        st.dataframe(dfm, use_container_width=True)

# -----------------------------
# KPI
# -----------------------------
elif menu == "KPI":
    st.title("Indicadores KPI")
    ventas = consultar("SELECT * FROM ventas")
    pedidos = consultar("SELECT * FROM pedidos")
    equipos = consultar("SELECT * FROM equipos")
    mantenimiento = consultar("SELECT * FROM mantenimiento")
    clientes = consultar("SELECT * FROM clientes")

    col1, col2, col3 = st.columns(3)
    col1.metric("Pedidos registrados", len(pedidos))
    col2.metric("Ingresos", f"${ventas['venta_total'].sum() if not ventas.empty else 0:,.0f}")
    col3.metric("Utilidad", f"${ventas['utilidad'].sum() if not ventas.empty else 0:,.0f}")

    col4, col5, col6 = st.columns(3)
    recurrentes = ventas.groupby("cliente_id").size().reset_index(name="compras") if not ventas.empty else pd.DataFrame()
    col4.metric("Clientes nuevos", len(clientes))
    col5.metric("Clientes recurrentes", len(recurrentes[recurrentes["compras"] > 1]) if not recurrentes.empty else 0)
    entregados = pedidos[pedidos["estado"] == "Entregado"] if not pedidos.empty else pd.DataFrame()
    col6.metric("Pedidos entregados", len(entregados))

    if not equipos.empty:
        equipos["disponibilidad"] = ((equipos["horas_disponibles"] - equipos["horas_detencion"]) / equipos["horas_disponibles"] * 100).round(2)
        st.subheader("Disponibilidad de equipos")
        st.plotly_chart(px.bar(equipos, x="nombre", y="disponibilidad", title="Disponibilidad %"), use_container_width=True)

    if not mantenimiento.empty:
        st.subheader("Cumplimiento de mantenimiento")
        st.plotly_chart(px.pie(mantenimiento, names="estado", title="Estado del plan de mantenimiento"), use_container_width=True)

# -----------------------------
# REPORTES
# -----------------------------
elif menu == "Reportes":
    st.title("Reportes y exportación")
    opcion = st.selectbox("Selecciona reporte", ["ventas", "clientes", "costos", "inventario", "mantenimiento", "pedidos"])
    if opcion == "ventas":
        df = consultar("SELECT v.*, c.nombre AS cliente FROM ventas v LEFT JOIN clientes c ON v.cliente_id=c.id")
    elif opcion == "mantenimiento":
        df = consultar("SELECT m.*, e.nombre AS equipo FROM mantenimiento m LEFT JOIN equipos e ON m.equipo_id=e.id")
    else:
        df = consultar(f"SELECT * FROM {opcion}")
    st.dataframe(df, use_container_width=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        exportar_excel(df, f"reporte_{opcion}")
    with c2:
        exportar_csv(df, f"reporte_{opcion}")
    with c3:
        exportar_pdf(df, f"reporte_{opcion}")

# -----------------------------
# MANUAL
# -----------------------------
elif menu == "Manual rápido":
    st.title("Manual rápido de usuario")
    st.markdown("""
    ### 1. Clientes
    Registra clientes particulares, colegios, empresas o instituciones.

    ### 2. Pedidos
    Crea pedidos y controla su estado: cotización, diseño, producción, terminado o entregado.

    ### 3. Diseño
    Marca si el cliente trae diseño propio o si requiere apoyo. Este punto respalda la innovación del proyecto.

    ### 4. Producción
    Controla tipo de trabajo, cantidad, tiempo, responsable y estado.

    ### 5. Inventario
    Registra insumos y revisa alertas de stock bajo o crítico.

    ### 6. Costos
    Separa costos del emprendimiento y costos personales/familiares.

    ### 7. Ventas
    Calcula venta total, costos y utilidad automáticamente.

    ### 8. Equipos y mantenimiento
    Controla disponibilidad, próximos mantenimientos e historial de fallas.

    ### 9. Reportes
    Exporta la información en Excel, CSV o PDF.

    ### Ejecutar en computador
    ```bash
    streamlit run app.py
    ```

    ### Ejecutar para abrir desde celular
    ```bash
    streamlit run app.py --server.address 0.0.0.0
    ```
    Luego abre en el celular la URL local que entrega Streamlit.
    """)
