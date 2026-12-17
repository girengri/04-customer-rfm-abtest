import os
import logging
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from scipy import stats

# 1. Forzar directorio raíz del proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE_DIR)
os.makedirs("resultados", exist_ok=True)

logging.basicConfig(
    filename="resultados/rfm_pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)
logging.info("Inicio pipeline RFM")

# 2. Conexión a MySQL (AJUSTA TU CONTRASEÑA)
USER = "root"
PASSWORD = "123456"
HOST = "localhost"
PORT = "3306"
DB = "retail_analysis"

engine = create_engine(f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB}")

# 3. Leer tablas desde MySQL
query = """
SELECT 
    s.sale_id,
    s.sale_date,
    s.customer_id,
    c.customer_name,
    s.quantity,
    s.discount,
    p.unit_price,
    (s.quantity * p.unit_price * (1 - s.discount)) AS revenue
FROM sales s
JOIN customers c ON s.customer_id = c.customer_id
JOIN products p ON s.product_id = p.product_id
"""

df = pd.read_sql(query, engine)
df["sale_date"] = pd.to_datetime(df["sale_date"])

# Fecha de referencia: última venta registrada en la base
fecha_ref = df["sale_date"].max()
print("Fecha de referencia:", fecha_ref.date())

# 4. Cálculo de métricas RFM por cliente
rfm = df.groupby(["customer_id", "customer_name"]).agg(
    ultima_compra=("sale_date", "max"),
    frequency=("sale_id", "nunique"),
    monetary=("revenue", "sum"),
    ticket_promedio=("revenue", "mean")
).reset_index()

rfm["recency_days"] = (fecha_ref - rfm["ultima_compra"]).dt.days

# 5. Puntuación 1 a 5 (recency invertida: menor días = mayor score)
rfm["r_score"] = pd.qcut(
    rfm["recency_days"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

rfm["f_score"] = pd.qcut(
    rfm["frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["m_score"] = pd.qcut(
    rfm["monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

# 6. Segmentación por reglas simples de negocio
def asignar_segmento(row):
    r, f, m = row["r_score"], row["f_score"], row["m_score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "VIP"
    elif f >= 4 and m >= 3:
        return "Leal"
    elif r <= 2 and f >= 3 and m >= 3:
        return "En riesgo"
    elif r >= 4 and f <= 2:
        return "Nuevo / Prometedor"
    elif r <= 2 and f <= 2:
        return "Hibernando"
    else:
        return "Ocasional"

rfm["segmento"] = rfm.apply(asignar_segmento, axis=1)

# 7. Cargar tabla customer_rfm a MySQL
tabla_destino = rfm[[
    "customer_id", "customer_name", "recency_days", "frequency",
    "monetary", "r_score", "f_score", "m_score", "rfm_score", "segmento"
]].copy()

tabla_destino.to_sql("customer_rfm", engine, if_exists="replace", index=False)
print("Tabla customer_rfm cargada en MySQL.")
print(tabla_destino.head(10))

# 8. Prueba t de Student: ticket promedio Nuevo vs Recurrente
# Regla de cohorte: cliente nuevo si su primera compra es dic-2026
primera_compra = df.groupby("customer_id")["sale_date"].min().reset_index()
primera_compra.columns = ["customer_id", "primera_fecha"]
primera_compra["cohorte"] = np.where(
    primera_compra["primera_fecha"] >= "2026-12-01", "Nuevo", "Recurrente"
)

df_cohorte = df.merge(primera_compra, on="customer_id", how="left")
ticket_por_cliente = df_cohorte.groupby(["customer_id", "cohorte"])["revenue"].mean().reset_index()

nuevos = ticket_por_cliente[ticket_por_cliente["cohorte"] == "Nuevo"]["revenue"]
recurrentes = ticket_por_cliente[ticket_por_cliente["cohorte"] == "Recurrente"]["revenue"]

t_stat, p_val = stats.ttest_ind(nuevos, recurrentes, equal_var=False)

print("\n=== PRUEBA T DE STUDENT ===")
print(f"Ticket promedio Nuevo: {nuevos.mean():.2f}")
print(f"Ticket promedio Recurrente: {recurrentes.mean():.2f}")
print(f"t-stat: {t_stat:.4f}, p-value: {p_val:.4f}")
print("Conclusión:", "Diferencia significativa (p < 0.05)" if p_val < 0.05 else "No hay evidencia suficiente de diferencia (p >= 0.05)")

# 9. Resumen por segmento y exportación de evidencias
resumen = rfm.groupby("segmento").agg(
    clientes=("customer_id", "count"),
    ingreso_total=("monetary", "sum"),
    ticket_promedio=("ticket_promedio", "mean"),
    recencia_promedio=("recency_days", "mean")
).reset_index().sort_values("ingreso_total", ascending=False)

resumen.to_csv("resultados/resumen_rfm.csv", index=False)
rfm.to_csv("resultados/clientes_rfm.csv", index=False)

print("\n=== RESUMEN POR SEGMENTO ===")
print(resumen)

logging.info("Pipeline RFM finalizado correctamente")