import pandas as pd

rechazadas = pd.read_csv("data/processed/rechazadas.csv", dtype=str, keep_default_na=False)

print("Total de filas rechazadas: ", len(rechazadas))

print(rechazadas["motivo"].value_counts().to_string())

print()

print(rechazadas[["fila_archivo","id_transaccion","motivo"]].head(10).to_string(index=False))