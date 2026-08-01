import streamlit as st
import pandas as pd
import os
import urllib.parse


st.set_page_config(page_title="Cotizador FWC Panini", page_icon="🏆", layout="wide")


#
@st.cache_data
def cargar_inventario():

    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_archivo = os.path.join(directorio_actual, 'Lote_700_Estampas_Panini.xlsx')

    try:
        df = pd.read_excel(ruta_archivo, sheet_name='Detalle del Lote')

        df = df[df['Inventario Total'] > 0].copy()
        df['Nombre_Estampa'] = df['Equipo'] + " " + df['Número de Estampa'].astype(str)
        return df
    except FileNotFoundError:
        st.error("⚠️ Base de datos no encontrada.")
        st.info(
            f"Asegúrate de que el archivo se llame exactamente 'Lote_700_Estampas_Panini.xlsx' y esté aquí:\n`{ruta_archivo}`")
        return pd.DataFrame()


df = cargar_inventario()


if 'carrito' not in st.session_state:
    st.session_state.carrito = {}


st.title(" Catálogo Panini (Inventario Completo)")
st.markdown("---")

col_main, col_sidebar = st.columns([2, 1], gap="large")

with col_main:
    st.subheader(" Disponibles en Stock")
    busqueda = st.text_input(" Buscar por código de país (Ej. MEX, ARG, QAT):").strip().upper()

    if busqueda:
        df_mostrar = df[df['Equipo'].str.contains(busqueda)]
    else:
        df_mostrar = df.head(50)
        st.caption("Mostrando las primeras 50 piezas. Utiliza el buscador para localizar equipos específicos.")

    st.markdown("---")

    if not df_mostrar.empty:
        for _, row in df_mostrar.iterrows():
            nombre = row['Nombre_Estampa']

            stock_max = int(row['Inventario Total'])

            c1, c2, c3 = st.columns([2, 1, 1])
            with c1:
                st.write(f"**{nombre}**")
                st.caption(f"Stock disponible: {stock_max}")
            with c2:
                cant = st.number_input("Cant", min_value=1, max_value=stock_max, key=f"num_{nombre}",
                                       label_visibility="collapsed")
            with c3:
                if st.button("Agregar", key=f"btn_{nombre}", use_container_width=True, type="primary"):
                    actual_en_carrito = st.session_state.carrito.get(nombre, 0)
                    if actual_en_carrito + cant <= stock_max:
                        st.session_state.carrito[nombre] = actual_en_carrito + cant
                        st.rerun()
                    else:
                        st.error("Supera stock")
    else:
        st.info("No se encontraron coincidencias.")


with col_sidebar:
    st.header("🛒 Tu Pedido")
    total_piezas = sum(st.session_state.carrito.values())

    if total_piezas >= 700:
        precio_unitario = 2.00
        etiqueta = " Lote Mayorista"
    elif total_piezas >= 100:
        precio_unitario = 3.50
        etiqueta = " Kit Menudeo"
    else:
        precio_unitario = 3.60
        etiqueta = "🏷 Precio Regular"

    if total_piezas > 0:
        with st.container(border=True):
            for item, cant in st.session_state.carrito.items():
                st.write(f"• {item} (x{cant})")

            st.divider()
            st.metric("Total de Piezas", total_piezas, delta=etiqueta, delta_color="normal")

            total_pagar = total_piezas * precio_unitario
            st.subheader(f"Total: ${total_pagar:,.2f} MXN")

            if st.button("🗑️ Vaciar Carrito", use_container_width=True):
                st.session_state.carrito = {}
                st.rerun()


            numero_whatsapp = "525579919336"
            mensaje_pedido = "¡Hola! Quiero armar este kit de estampas Panini: \n\n"
            for item, cant in st.session_state.carrito.items():
                mensaje_pedido += f"• {item} (x{cant})\n"
            mensaje_pedido += f"\n*Total a pagar:* ${total_pagar:,.2f} MXN\n"
            mensaje_pedido += f"*Promoción aplicada:* {etiqueta}"

            url_wa = f"https://wa.me/{numero_whatsapp}?text={urllib.parse.quote(mensaje_pedido)}"
            st.link_button("📲 Enviar Pedido por WhatsApp", url_wa, use_container_width=True)
    else:
        st.write("Selecciona estampas del catálogo para comenzar tu cotización.")
