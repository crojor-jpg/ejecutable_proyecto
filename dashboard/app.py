import streamlit as st
import pandas as pd
from SPARQLWrapper import SPARQLWrapper, JSON
import matplotlib.pyplot as plt

# =====================================================
# CONFIGURACIÓN GENERAL
# =====================================================

st.set_page_config(
    page_title="Sistema Semántico de Gestión de Inventarios",
    layout="wide"
)

st.markdown("""
<style>
h1 { font-size: 2.1rem !important; }
h2 { font-size: 1.6rem !important; }
h3 { font-size: 1.3rem !important; }
p, span, div { font-size: 0.95rem !important; }
.dataframe { font-size: 0.85rem !important; }
section[data-testid="stSidebar"] * { font-size: 0.9rem !important; }
</style>
""", unsafe_allow_html=True)

st.title("Sistema Semántico de Gestión para Inventarios de Productos Perecederos")
st.caption("Dashboard de alertas, sostenibilidad e indicadores basado en Web Semántica")
st.divider()

SPARQL_ENDPOINT = "http://localhost:3030/inventario_sostenible_TFG/query"

# =====================================================
# FUNCIONES AUXILIARES
# =====================================================

def run_query(query):
    sparql = SPARQLWrapper(SPARQL_ENDPOINT)
    sparql.setQuery(query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    return pd.DataFrame(
        [{k: v["value"] for k, v in r.items()}
         for r in results["results"]["bindings"]]
    )

def uri(val):
    return val.split("#")[-1]

# =====================================================
# SIDEBAR – ÍNDICE
# =====================================================

st.sidebar.title("📌 Índice del panel")
vista = st.sidebar.radio(
    "Selecciona un módulo:",
    [
        "🔴 Alertas de caducidad",
        "🟡 Sobrestock y baja rotación",
        "🟢 Sostenibilidad ambiental",
        "📊 Indicadores gráficos"
    ]
)

# =====================================================
# 5.4.2 ALERTAS DE CADUCIDAD
# =====================================================

if vista == "🔴 Alertas de caducidad":
    st.header("🔴 Panel de alertas de caducidad")

    query = """
    PREFIX inv: <http://www.ejemplo.org/inventario#>

    SELECT ?producto ?dias
    WHERE {
      ?producto a inv:Producto .
      ?producto inv:diasRestantes ?dias .
    }
    ORDER BY ?dias
    """

    df = run_query(query)

    if df.empty:
        st.success("🟢 No hay productos en riesgo de caducidad.")
    else:
        df["Producto"] = df["producto"].apply(uri)
        df["Días restantes"] = df["dias"].astype(int)

        def semaforo(d):
            if d < 3: return "🔴"
            if d <= 7: return "🟡"
            return "🟢"

        df["Estado"] = df["Días restantes"].apply(semaforo)

        st.dataframe(
            df[["Estado", "Producto", "Días restantes"]],
            use_container_width=True
        )

# =====================================================
# 5.4.3 SOBRESTOCK Y BAJA ROTACIÓN
# =====================================================

elif vista == "🟡 Sobrestock y baja rotación":
    st.header("🟡 Panel de sobrestock y baja rotación")

    query = """
    PREFIX inv: <http://www.ejemplo.org/inventario#>

    SELECT ?producto ?rotacion ?stock
    WHERE {
      ?producto a inv:Producto .
      ?producto inv:indiceRotacion ?rotacion .
      ?producto inv:cantidadEnStock ?stock .
      FILTER(?rotacion < 0.4)
    }
    ORDER BY ?rotacion
    """

    df = run_query(query)

    if df.empty:
        st.success("🟢 No se detectan situaciones de sobrestock.")
    else:
        df["Producto"] = df["producto"].apply(uri)
        df["Rotación"] = df["rotacion"].astype(float)
        df["Stock"] = df["stock"].astype(int)

        st.warning("🟡 Productos con riesgo de sobrestock")
        st.dataframe(
            df[["Producto", "Rotación", "Stock"]],
            use_container_width=True
        )

# =====================================================
# 5.4.4 SOSTENIBILIDAD AMBIENTAL (SIN GRÁFICO)
# =====================================================

elif vista == "🟢 Sostenibilidad ambiental":
    st.header("🟢 Panel de sostenibilidad ambiental")

    query_huella = """
    PREFIX inv: <http://www.ejemplo.org/inventario#>

    SELECT ?producto ?huella
    WHERE {
      ?producto a inv:Producto .
      ?producto inv:huellaCO2 ?huella .
    }
    """

    query_sost = """
    PREFIX inv: <http://www.ejemplo.org/inventario#>

    SELECT DISTINCT ?producto
    WHERE {
      ?producto a inv:Producto .
      ?producto inv:tieneEtiquetaSostenibilidad ?e .
    }
    """

    df_huella = run_query(query_huella)
    df_sost = run_query(query_sost)

    df_huella["Producto"] = df_huella["producto"].apply(uri)
    df_huella["Huella CO₂"] = df_huella["huella"].astype(float)
    df_sost["Producto"] = df_sost["producto"].apply(uri)

    total = len(df_huella)
    alta_huella = len(df_huella[df_huella["Huella CO₂"] >= 5])
    sostenibles = len(df_sost)

    c1, c2, c3 = st.columns(3)
    c1.metric("🌱 Productos sostenibles", sostenibles)
    c2.metric("⚠️ Alta huella CO₂", alta_huella)
    c3.metric("📦 Total productos", total)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🌱 Productos sostenibles")
        if df_sost.empty:
            st.info("No se han identificado productos sostenibles.")
        else:
            st.dataframe(df_sost[["Producto"]], use_container_width=True)

    with col2:
        st.subheader("⚠️ Productos con alta huella de CO₂")
        df_alta = df_huella[df_huella["Huella CO₂"] >= 5]
        if df_alta.empty:
            st.success("No hay productos con huella elevada.")
        else:
            st.dataframe(
                df_alta[["Producto", "Huella CO₂"]],
                use_container_width=True
            )

# =====================================================
# 5.4.5 INDICADORES GRÁFICOS
# =====================================================

elif vista == "📊 Indicadores gráficos":
    st.header("📊 Visualización gráfica de indicadores")

    col1, col2 = st.columns(2)

    # Distribución por días restantes (donut)
    with col1:
        query_dias = """
        PREFIX inv: <http://www.ejemplo.org/inventario#>

        SELECT ?dias
        WHERE {
          ?p a inv:Producto .
          ?p inv:diasRestantes ?dias .
        }
        """
        df_dias = run_query(query_dias)

        if not df_dias.empty:
            dias = df_dias["dias"].astype(int)
            valores = [
                (dias < 3).sum(),
                ((dias >= 3) & (dias <= 7)).sum(),
                (dias > 7).sum()
            ]

            fig1, ax1 = plt.subplots(figsize=(3.8, 3.8), dpi=100)
            ax1.pie(
                valores,
                labels=["<3 días", "4–7 días", ">7 días"],
                autopct="%1.1f%%",
                startangle=90
            )
            ax1.axis("equal")
            ax1.set_title("Distribución por días restantes")
            st.pyplot(fig1)

    # Evolución de la rotación media
    with col2:
        query_rot = """
        PREFIX inv: <http://www.ejemplo.org/inventario#>

        SELECT ?rotacion
        WHERE {
          ?p a inv:Producto .
          ?p inv:indiceRotacion ?rotacion .
        }
        """
        df_rot = run_query(query_rot)

        if not df_rot.empty:
            fig2, ax2 = plt.subplots(figsize=(4, 3))
            df_rot["rotacion"].astype(float).plot(
                kind="line", marker="o", ax=ax2
            )
            ax2.set_title("Evolución de la rotación media")
            ax2.set_ylabel("Índice de rotación")
            st.pyplot(fig2)
