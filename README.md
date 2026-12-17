# 📊 Caso 4 — Segmentación RFM y Análisis Estadístico de Cohortes

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-blue?logo=mysql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black)
![SciPy](https://img.shields.io/badge/SciPy-Statistics-8CAAE6?logo=scipy&logoColor=white)

**Autor:** Giovany Rendon
**Fecha:** Diciembre 2026  
**Caso:** 4 de 5 — Portafolio de Analítica de Datos

---

## 📌 1. Contexto del Problema
El equipo comercial necesita priorizar acciones de retención y reactivación, pero no tiene una segmentación objetiva de sus clientes ni sabe si la diferencia de ticket entre clientes nuevos y recurrentes es real o producto del azar.

## 🎯 2. Objetivo y Priorización
| Prioridad | Pregunta de negocio | Técnica / Salida |
|---|---|---|
| Alta | ¿Qué clientes generan más valor y quiénes están en riesgo? | Segmentación RFM con cuantiles 1–5 y reglas de negocio |
| Alta | ¿La diferencia de ticket entre nuevos y recurrentes es significativa? | Prueba t de Student (p-value) |
| Media | ¿Cuánto aporta cada segmento al ingreso y al ticket promedio? | Dashboard ejecutivo en Power BI |
| Media | ¿Cómo se distribuyen frecuencia y monto por segmento? | Gráfico de dispersión y matriz |

## 🏗️ 3. Proceso y Reglas de Negocio
- **Fuente central:** MySQL 8.0 (`retail_analysis`).
- **Cálculo en Python:** conexión con SQLAlchemy/pymysql, cálculo de `recency_days`, `frequency`, `monetary`, puntajes `r_score`, `f_score`, `m_score` (1 a 5) y `rfm_score`.
- **Desempate para cuantiles:** `pd.qcut(x.rank(method="first"), 5, labels=...)` para evitar colapso de bordes por valores repetidos en recencia, frecuencia y monto.
- **Segmentación:** VIP, Leal, En riesgo, Nuevo/Prometedor, Hibernando, Ocasional.
- **Carga:** tabla `customer_rfm` de vuelta a MySQL.
- **Estadística:** prueba t de Welch (`equal_var=False`) para comparar ticket promedio de cohortes Nuevo vs. Recurrente; significancia con p-value < 0.05.
- **Visualización:** Power BI conectado directo a MySQL. En la Página 2, la dispersión usa **No resumir** en Eje X/Y y Tamaño (cada burbuja = un cliente); las barras de cohortes usan la columna `cohorte` calculada por DAX o en MySQL.

```mermaid
flowchart LR
    A[(MySQL retail_analysis<br/>sales + customers + products)] --> B[Python pandas + SciPy<br/>Cálculo RFM + t-test]
    B --> C[(MySQL customer_rfm)]
    C --> D[Power BI<br/>Dashboard Ejecutivo]
```

![Modelo de datos](assets/modelo_datos_rfm.png)
![Tabla en MySQL](assets/tabla_mysql_rfm.png)

## 📊 4. Evidencia
### Resumen por segmento y prueba estadística (Python)
![Consola Python](assets/consola_python_rfm.png)

### Dashboard Página 1 — Segmentación RFM
![Dashboard RFM](assets/dashboard_rfm.png)

### Dashboard Página 2 — Comportamiento y cohortes
![Dashboard cohortes](assets/dashboard_cohortes.png)

### Matriz de segmentos
![Matriz segmentos](assets/matriz_segmentos.png)

## 💡 5. Hallazgos y Recomendación
- **Segmentos:** el segmento **VIP** (1 cliente) tiene el mayor ticket promedio (**$2.744,69**), seguido de **Nuevo / Prometedor** (**$2.566,71**) y **Leal** (**$2.430,00**); **Hibernando** presenta el menor ticket (**$1.551,14**) y la mayor recencia promedio (16 días).
- **Prueba t de Student:** ticket promedio Nuevo = **$2.566,71**, Recurrente = **$2.137,17**; `t-stat = 0.4382`, **p-value = 0.7282** (≥ 0.05). La diferencia **no es estadísticamente significativa** con la muestra actual de 6 clientes.
- **Recomendación:** mantener campaña de segunda compra para Nuevos/Prometedores y reactivación para Hibernando, pero validar la significancia estadística cuando se amplíe la base de clientes.

## 🧠 6. Aprendizajes y Próximos Pasos
- **Qué funcionó:** usar MySQL como fuente central evitó duplicidad de datos; `rank(method="first")` + `pd.qcut` permitió puntuar R, F y M de forma reproducible sin errores por empates; la prueba t añadió rigor estadístico y evitó sobreinterpretar diferencias numéricas pequeñas.
- **Qué mejoraría:** ampliar el histórico de clientes para que la prueba t tenga mayor potencia estadística, agregar un modelo de propensión de compra y automatizar el pipeline con cron/scheduler.
- **Próximo paso:** Proyecto 5 — pipeline end-to-end que integre SQL, Python y Power BI con actualización documentada.

---

> 🧪 **EJERCICIO SIMULADO** · Datos ficticios con fines de portafolio. No atribuible a un cliente real.