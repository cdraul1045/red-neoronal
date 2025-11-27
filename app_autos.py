import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import pandas as pd
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox

# -----------------------------
# ENTRENAMIENTO DEL MODELO
# -----------------------------
df = pd.read_excel("datos_autos.xlsx")

# Variables
X = df[["kilometraje", "anio", "puertas", "motor", "transmision_automatica"]].values
y = df["precio"].values

# Normalizar
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train/Test
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

# Modelo
model = Sequential([
    Dense(64, input_dim=X.shape[1], activation='relu'),
    Dense(32, activation='relu'),
    Dense(16, activation='relu'),
    Dense(1, activation='linear')
])

model.compile(optimizer='adam', loss='mse')
model.fit(X_train, y_train, epochs=50, validation_split=0.2, verbose=0)

# Predicción para toda la data
predicciones = model.predict(X_scaled)
df["precio_estimado"] = predicciones

# -----------------------------
# FUNCIÓN PARA BUSCAR AUTOS
# -----------------------------
def buscar_autos():
    try:
        presupuesto = float(entry_presupuesto.get())
        max_km = float(entry_km.get())
    except:
        messagebox.showerror("Error", "Ingrese valores válidos.")
        return

    # Filtrar autos
    resultados = df[(df["precio_estimado"] <= presupuesto) & (df["kilometraje"] <= max_km)]

    # Limpiar tabla
    for row in tabla.get_children():
        tabla.delete(row)

    # Sin resultados
    if resultados.empty:
        messagebox.showinfo("Sin resultados", "No hay autos que cumplan con ese presupuesto y kilometraje.")
        return

    # Insertar resultados
    for _, auto in resultados.iterrows():
        tabla.insert("", tk.END, values=(
            int(auto["kilometraje"]),
            int(auto["anio"]),
            int(auto["puertas"]),
            auto["motor"],
            "Sí" if auto["transmision_automatica"] == 1 else "No",
            f"${float(auto['precio']):.2f}",
            f"${float(auto['precio_estimado']):.2f}"
        ))


# -----------------------------
# INTERFAZ GRÁFICA (Tkinter)
# -----------------------------
ventana = tk.Tk()
ventana.title("Buscador de Autos con IA")
ventana.geometry("900x500")

# Entradas
tk.Label(ventana, text="Presupuesto máximo ($):").grid(row=0, column=0, padx=10, pady=10)
entry_presupuesto = tk.Entry(ventana)
entry_presupuesto.grid(row=0, column=1, padx=10, pady=10)

tk.Label(ventana, text="Kilometraje máximo:").grid(row=1, column=0, padx=10, pady=10)
entry_km = tk.Entry(ventana)
entry_km.grid(row=1, column=1, padx=10, pady=10)

# Botón
btn_buscar = tk.Button(ventana, text="Buscar Autos", command=buscar_autos, bg="green", fg="white")
btn_buscar.grid(row=2, column=0, columnspan=2, pady=10)

# Tabla
columnas = ("Kilometraje", "Año", "Puertas", "Motor", "Automático", "Precio Real", "Precio Estimado")
tabla = ttk.Treeview(ventana, columns=columnas, show="headings", height=15)

for col in columnas:
    tabla.heading(col, text=col)
    tabla.column(col, width=120)

tabla.grid(row=3, column=0, columnspan=2, padx=10, pady=10)

ventana.mainloop()
