# Datos

| Carpeta | Qué contiene | ¿Se sube a GitHub? |
|---|---|---|
| `raw/` | Archivos tal como llegan de la fuente. **No se modifican nunca.** | Sí (son datos ficticios del curso) |
| `processed/` | Archivos que genera el pipeline (`src/etl_transacciones.py`). | No: se regeneran ejecutando el script |

> En un proyecto real, los datos crudos con información de clientes **no** se suben a GitHub: viven en un almacenamiento en la nube (por ejemplo, Amazon S3) con acceso controlado.
