"""
ETL de transacciones bancarias · CIIP LATAM · Módulo 0
=====================================================
Lee el archivo crudo, lo limpia y genera cuatro archivos en data/processed/:

  transacciones_limpias.csv  -> filas válidas, listas para el reporte
  duplicados.csv             -> copias exactas eliminadas (con su número de fila original)
  rechazadas.csv             -> filas inválidas, tal como llegaron, con el MOTIVO del rechazo
  reporte_ciudad.csv         -> total en soles por ciudad (solo transacciones APROBADAS)

Ninguna fila se pierde en silencio: al final se imprime la conciliación
    filas leídas = duplicados + rechazadas + válidas

Uso (desde la carpeta raíz del repositorio):
    python src/etl_transacciones.py
    python src/etl_transacciones.py data/raw/otro_archivo.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "data/raw/transacciones_bancarias_2026-11-20.csv"
SALIDA = RAIZ / "data/processed"
TIPO_CAMBIO = 3.75                      # supuesto del ejercicio: soles por dólar
FORMATOS_FECHA = ["%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M", "%Y/%m/%d %H:%M:%S"]
MONEDAS = {"PEN": "PEN", "SOLES": "PEN", "S/": "PEN", "USD": "USD", "DÓLARES": "USD"}


def a_fecha(texto):
    """Prueba cada formato conocido; si ninguno encaja devuelve NaT (fecha ilegible)."""
    for formato in FORMATOS_FECHA:
        valor = pd.to_datetime(texto, format=formato, errors="coerce")
        if pd.notna(valor):
            return valor
    return pd.NaT


def a_numero(texto):
    """'S/ 1,250.50' -> 1250.50 · '1250,50' -> 1250.50 · ' x ' o '' -> NaN (ilegible)."""
    t = texto.replace("S/", "").replace(" ", "")
    if "," in t and "." in t:          # la coma separa miles
        t = t.replace(",", "")
    elif "," in t:                     # la coma es decimal
        t = t.replace(",", ".")
    return pd.to_numeric(t, errors="coerce")


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)

    # ---------- 1. EXTRAER ----------
    crudo = pd.read_csv(ARCHIVO, dtype=str, keep_default_na=False)
    crudo.insert(0, "fila_archivo", crudo.index + 2)   # fila 1 = encabezado
    print(f"[1] Filas leídas: {len(crudo)}  ({ARCHIVO.name})")

    # ---------- 2. DUPLICADOS ----------
    columnas = [c for c in crudo.columns if c != "fila_archivo"]
    es_copia = crudo.duplicated(subset=columnas, keep="first")
    duplicados = crudo[es_copia]
    df = crudo[~es_copia].copy()
    duplicados.to_csv(SALIDA / "duplicados.csv", index=False)
    print(f"[2] Duplicados exactos eliminados: {len(duplicados)}  -> data/processed/duplicados.csv")

    # ---------- 3. ESTANDARIZAR TEXTO ----------
    df["canal"] = df["canal"].str.strip().str.upper()
    df["ciudad"] = df["ciudad"].str.strip().str.title()
    df["moneda"] = df["moneda"].str.strip().str.upper().map(MONEDAS)

    # ---------- 4. CONVERTIR FECHAS Y MONTOS ----------
    df["fecha_dt"] = df["fecha_hora"].apply(a_fecha)
    df["monto_num"] = df["monto"].apply(a_numero)

    # ---------- 5. VALIDAR: un motivo por fila (se revisa en este orden) ----------
    motivo = np.select(
        [df["id_cliente"].str.strip() == "",
         df["fecha_dt"].isna(),
         df["monto_num"].isna(),
         df["monto_num"] <= 0],
        ["sin cliente", "fecha ilegible", "monto ilegible", "monto <= 0"],
        default="")
    invalida = motivo != ""

    # Las rechazadas se guardan con sus valores ORIGINALES, para que se vea qué llegó mal.
    rechazadas = crudo.loc[df.index[invalida]].copy()
    rechazadas["motivo"] = motivo[invalida]
    rechazadas.to_csv(SALIDA / "rechazadas.csv", index=False)
    print(f"[3] Filas rechazadas por reglas: {len(rechazadas)}  -> data/processed/rechazadas.csv")
    for m, n in rechazadas["motivo"].value_counts().items():
        print(f"      - {m:<15} {n:>3}")

    # ---------- 6. TRANSFORMAR LAS VÁLIDAS ----------
    validas = df[~invalida].copy()
    validas["fecha_hora"] = validas["fecha_dt"]
    validas["monto"] = validas["monto_num"]
    validas["monto_pen"] = validas["monto"].where(validas["moneda"] == "PEN", validas["monto"] * TIPO_CAMBIO)
    validas = validas.drop(columns=["fecha_dt", "monto_num"])
    validas.to_csv(SALIDA / "transacciones_limpias.csv", index=False)
    print(f"[4] Filas válidas: {len(validas)}  -> data/processed/transacciones_limpias.csv")

    # ---------- 7. CONCILIACIÓN ----------
    total = len(duplicados) + len(rechazadas) + len(validas)
    estado = "OK" if total == len(crudo) else "ERROR"
    print(f"[5] Conciliación: {len(crudo)} = {len(duplicados)} duplicados + "
          f"{len(rechazadas)} rechazadas + {len(validas)} válidas  -> {estado}")

    # ---------- 8. SERVIR: reporte por ciudad ----------
    reporte = (validas[validas["estado"] == "APROBADA"]
               .groupby("ciudad")
               .agg(transacciones=("id_transaccion", "count"), total_soles=("monto_pen", "sum"))
               .round(2)
               .sort_values("total_soles", ascending=False))
    reporte.to_csv(SALIDA / "reporte_ciudad.csv")
    print("[6] Reporte por ciudad (APROBADAS)  -> data/processed/reporte_ciudad.csv")
    print(reporte.to_string())


if __name__ == "__main__":
    main()
