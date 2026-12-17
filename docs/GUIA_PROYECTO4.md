# 📕 Guía Técnica — Proyecto 4: Segmentación RFM y Estadística Aplicada

**Autor:** Giovany Rendon 
**Fecha:** Diciembre 2026  
**Repositorio:** `04-customer-rfm-abtest`  
**Versión:** 1.1

---

## 1. Objetivo de la Guía
Explicar paso a paso cómo construir un pipeline que lee ventas desde MySQL, calcula métricas RFM y puntajes 1–5 por cliente, segmenta clientes, ejecuta una prueba t de Student y guarda los resultados en MySQL para visualizarlos en Power BI.

## 2. Requisitos Previos
- MySQL 8.0 con la base `retail_analysis` (`sales`, `products`, `regions`, `customers`).
- Python 3.9+ con `pandas`, `sqlalchemy`, `pymysql`, `scipy`.
- Power BI Desktop.

## 3. Modelo de Datos y Relaciones
- `customers` (dimensión): `customer_id` (PK), `customer_name`, `registration_date`.
- `sales` (hecho): `sale_id`, `sale_date`, `customer_id`, `product_id`, `region_id`, `quantity`, `discount`.
- `customer_rfm` (tabla analítica): `customer_id` (PK/FK), `customer_name`, `recency_days`, `frequency`, `monetary`, `r_score`, `f_score`, `m_score`, `rfm_score`, `segmento`.

## 4. Explicación Línea por Línea del Script

| Bloque | Código / Función | Qué hace | Por qué se usa |
|---|---|---|---|
| Entorno | `os.chdir(BASE_DIR)` | Cambia el directorio de trabajo a la raíz del proyecto | Evita errores de rutas como `FileNotFoundError` |
| Conexión | `create_engine("mysql+pymysql://...")` | Crea la conexión a MySQL | Permite leer y escribir tablas |
| Lectura | `pd.read_sql(query, engine)` | Ejecuta SQL y devuelve un DataFrame | Trae ventas con ingreso neto |
| Métricas | `groupby(...).agg(...)` | Agrupa por cliente y calcula última compra, frecuencia y monto | Base de RFM |
| Recencia | `(fecha_ref - ultima_compra).dt.days` | Días desde la última compra | Menor recencia = mejor |
| Puntajes | `pd.qcut(x.rank(method="first"), 5, labels=...)` | Desempata valores repetidos y divide en 5 grupos | Evita el error `Bin labels must be one fewer...`; recencia invertida: cliente más reciente = 5 |
| RFM total | `r_score + f_score + m_score` | Suma de puntajes | Ordena prioridad del cliente |
| Segmento | `apply(asignar_segmento, axis=1)` | Aplica reglas de negocio por fila | Clasifica en VIP, Leal, En riesgo, etc. |
| Carga | `to_sql("customer_rfm", engine, if_exists="replace")` | Escribe la tabla en MySQL | Deja la base lista para Power BI |
| Estadística | `stats.ttest_ind(nuevos, recurrentes, equal_var=False)` | Prueba t de Welch | Valida si la diferencia de ticket es significativa |
| Evidencia | `to_csv("resultados/...")` | Exporta resumen y clientes | Permite auditar y compartir resultados |

## 5. Reglas de Segmentación
| Segmento | Regla | Acción sugerida |
|---|---|---|
| VIP | R≥4, F≥4, M≥4 | Fidelizar y pedir referidos |
| Leal | F≥4 y M≥3 | Programa de puntos |
| En riesgo | R≤2, F≥3, M≥3 | Campaña de reactivación |
| Nuevo / Prometedor | R≥4, F≤2 | Incentivar segunda compra |
| Hibernando | R≤2, F≤2 | Campaña de bajo costo |
| Ocasional | Resto | Nutrir con contenido/ofertas |

## 6. Interpretación de la Prueba t
- H0: ticket promedio Nuevo = ticket promedio Recurrente.
- Si `p-value < 0.05`, hay diferencia estadísticamente significativa.
- Interpretación de negocio: si Nuevo > Recurrente, conviene retener al nuevo con segunda compra; si Recurrente > Nuevo, conviene elevar el ticket de entrada.

### Resultado de este proyecto
- Ticket promedio Nuevo: **$2.566,71**
- Ticket promedio Recurrente: **$2.137,17**
- t-stat: **0.4382**
- p-value: **0.7282**
- Conclusión: como p-value ≥ 0.05, no se rechaza H0; no hay evidencia suficiente de diferencia significativa entre cohortes con esta muestra de 6 clientes.

## 7. Paso a Paso en Power BI

### 7.1 Conexión y modelo
1. Conectar a MySQL `retail_analysis` y cargar `customer_rfm`, `sales`, `customers`, `products`, `regions`.
2. Relacionar `sales` con dimensiones y `customer_rfm` con `customers`.

### 7.2 Medidas DAX
```dax
Total Clientes RFM = COUNTROWS(customer_rfm)
Ingreso Total RFM = SUM(customer_rfm[monetary])
Ticket Promedio RFM = AVERAGE(customer_rfm[monetary])
Recencia Promedio = AVERAGE(customer_rfm[recency_days])
Frecuencia Promedio = AVERAGE(customer_rfm[frequency])
% Clientes VIP = DIVIDE(CALCULATE([Total Clientes RFM], customer_rfm[segmento] = "VIP"), [Total Clientes RFM])
```

### 7.3 Página 1 — Resumen de Segmentación RFM
1. **4 tarjetas KPI:** Total Clientes RFM, Ingreso Total RFM, Ticket Promedio RFM, % Clientes VIP (fondo `#FFFFFF`, borde `#E0E0E0`, valor `#1F3864` 28–32 pt).
2. **Barras horizontales:** Eje Y `customer_rfm[segmento]`, Eje X `Ingreso Total RFM`, orden descendente, color `#2E75B6`.
3. **Donut:** Leyenda `segmento`, Valores `Total Clientes RFM`, paleta de 5 colores.
4. **Matriz:** Filas `segmento`, Valores `Total Clientes RFM`, `Ingreso Total RFM`, `Ticket Promedio RFM`, `Recencia Promedio`. Activar **barras de datos** en `Ingreso Total RFM` (clic derecho sobre el campo en Valores → Formato condicional → Barras de datos → color `#2E75B6`, desmarcar "Mostrar solo la barra").
5. **Cuadro de texto narrativo:** conclusión de negocio.

### 7.4 Página 2 — Comportamiento RFM y Prueba Estadística
**Título de página:** `Comportamiento RFM y Prueba Estadística`

#### Gráfico de dispersión: `Frecuencia vs Monto por Segmento`
1. Inserta **Gráfico de dispersión**.
2. En **Eje X** arrastra `customer_rfm[frequency]` y haz clic en la flecha del campo → cambia **Suma de frequency** por **No resumir**.
3. En **Eje Y** arrastra `customer_rfm[monetary]` → cámbialo a **No resumir**.
4. En **Leyenda** arrastra `customer_rfm[segmento]`.
5. En **Tamaño** arrastra `customer_rfm[recency_days]` → cámbialo a **No resumir**.
6. En **Detalles** arrastra `customer_rfm[customer_id]` para que cada burbuja sea un cliente.
7. **Por qué:** si dejas "Suma de...", Power BI suma todos los clientes en un solo punto; con "No resumir" cada cliente es una burbuja.

#### Gráfico de columnas agrupadas: `Ticket Promedio: Nuevo vs Recurrente`
Si el script no exportó `cohorte` a MySQL, crea la columna en Power BI:
```dax
Primera Compra Cliente = 
CALCULATE(
    MIN(sales[sale_date]),
    ALLEXCEPT(sales, sales[customer_id])
)

Cohorte = 
IF(
    sales[Primera Compra Cliente] >= DATE(2026,12,1),
    "Nuevo",
    "Recurrente"
)

Ticket Promedio Cohorte = 
DIVIDE(
    SUMX(sales, sales[quantity] * RELATED(products[unit_price]) * (1 - sales[discount])),
    DISTINCTCOUNT(sales[sale_id])
)
```
Luego:
1. Inserta **Gráfico de columnas agrupadas**.
2. **Eje X:** `sales[Cohorte]`.
3. **Eje Y:** `[Ticket Promedio Cohorte]`.
4. **Colores:** Nuevo `#2E75B6`, Recurrente `#70AD47`.
5. **Título:** `Ticket Promedio: Nuevo vs Recurrente`.

Alternativa en MySQL:
```sql
ALTER TABLE sales ADD COLUMN cohorte VARCHAR(20);

UPDATE sales s
JOIN (
    SELECT customer_id, MIN(sale_date) AS primera_fecha
    FROM sales
    GROUP BY customer_id
) p ON s.customer_id = p.customer_id
SET s.cohorte = CASE 
    WHEN p.primera_fecha >= '2026-12-01' THEN 'Nuevo'
    ELSE 'Recurrente'
END;
```
Luego refresca Power BI y usa `sales[cohorte]` como Eje X.

#### Cuadro de texto inferior (resultado de la prueba t)
> **"Prueba t de Student: p-value = 0.7282 (≥ 0.05). Diferencia no significativa. Ticket promedio Nuevo = $2.566,71 vs. Recurrente = $2.137,17. Conclusión: aunque los clientes nuevos muestran un ticket numéricamente mayor, la diferencia no es estadísticamente concluyente con la muestra actual (6 clientes); se recomienda ampliar el histórico antes de priorizar una campaña basada solo en esta diferencia."**

### 7.5 Normas UX/UI
- Fondo `#F8F9FA`, tarjetas `#FFFFFF`, borde `#E0E0E0`.
- Paleta de 5 colores: `#1F3864`, `#2E75B6`, `#70AD47`, `#ED7D31`, `#7F7F7F`.
- Tipografía `Segoe UI`, títulos 14 pt accionables, KPIs 28–32 pt, máximo 6 visuales por página, texto alternativo en cada visual.

## 8. Errores Comunes y Soluciones
| Error | Causa | Solución |
|---|---|---|
| `ValueError: Bin labels must be one fewer...` | `qcut` con valores repetidos y `duplicates="drop"` | Usar `x.rank(method="first")` antes de `qcut` |
| Dispersión muestra un solo punto o valores sumados | Campos agregados por defecto en Eje X/Y | Cambiar a **No resumir** y usar `customer_id` en Detalles |
| Barras solo muestra una barra | Eje X/Y usa fecha de registro en vez de cohorte | Crear columna `Cohorte` (Nuevo/Recurrente) o usar tabla de cohortes |
| Error de conexión MySQL | Usuario/contraseña/puerto | Verificar credenciales y puerto 3306 |
| p-value mal interpretado | Confundir con probabilidad de H0 | Explicar como evidencia contra H0 |

## 9. Checklist Final
- [ ] Tabla `customer_rfm` creada y poblada en MySQL.
- [ ] Script Python ejecutado sin errores y con log en `resultados/`.
- [ ] `resumen_rfm.csv` y `clientes_rfm.csv` generados.
- [ ] p-value calculado e interpretado.
- [ ] Dashboard de 2 páginas en Power BI con dispersión corregida y barras de cohorte.
- [ ] Capturas en `assets/`.
- [ ] README visual y esta guía en PDF publicados.
- [ ] Audio de NotebookLM y simulacro Junior/Mid generados.
- [ ] Proyecto publicado en LinkedIn y JSON ES/EN listo.