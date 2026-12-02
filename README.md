# Pipeline de transacciones bancarias · CIIP LATAM

**Programa de Alta Especialización en Ingeniería de Datos e IA en la Nube · Módulo 0**

Autor/a: _escribe aquí tu nombre_

## ¿Qué hace este repositorio?
Toma el archivo diario de transacciones de un banco (datos ficticios), lo limpia y genera un reporte de montos por ciudad en soles. Ninguna fila se pierde en silencio: las duplicadas y las rechazadas se guardan en archivos aparte, con su motivo.

```
data/raw/  ──►  src/etl_transacciones.py  ──►  data/processed/
 (crudo)         (extraer, limpiar,              transacciones_limpias.csv
                  validar, conciliar)            duplicados.csv
                                                 rechazadas.csv
                                                 reporte_ciudad.csv
```

## Estructura
```
.
├── .devcontainer/        configuración del entorno (Codespaces)
├── data/
│   ├── raw/              datos de entrada (no se modifican)
│   └── processed/        salidas del pipeline (no se versionan)
├── notebooks/            cuadernos de práctica
├── src/                  código del pipeline
├── .gitignore            archivos que Git debe ignorar
├── requirements.txt      librerías de Python
└── README.md
```

## Cómo ejecutarlo
1. Abre el repositorio en GitHub Codespaces (**Code → Codespaces → Create codespace on main**).
2. En la terminal:
   ```bash
   python src/etl_transacciones.py
   ```
3. Revisa los archivos generados en `data/processed/`.

## Resultado esperado
```
[1] Filas leídas: 1225
[2] Duplicados exactos eliminados: 25
[3] Filas rechazadas por reglas: 35
[4] Filas válidas: 1165
[5] Conciliación: 1225 = 25 duplicados + 35 rechazadas + 1165 válidas  -> OK
```

## Buenas prácticas de este repositorio
- Los datos crudos no se editan: toda corrección ocurre en el código.
- Las salidas se regeneran, por eso `data/processed/` está en `.gitignore`.
- Nunca se suben contraseñas ni llaves de acceso (`.env`, `*.pem` están en `.gitignore`).
