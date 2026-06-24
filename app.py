import sys
import joblib
import pandas as pd
import numpy as np
from flask import Flask, render_template, request
from selector import SelectorCaracteristicas  # ← Tu importación desde selector.py

# 🌟 TRUCO OBLIGATORIO PARA RENDER / GUNICORN 🌟
# Registramos la clase importada dentro del módulo '__main__' en memoria 
# para que joblib no lance un AttributeError al desempaquetar el pkl.
import __main__
__main__.SelectorCaracteristicas = SelectorCaracteristicas

app = Flask(__name__)

# Cargar el pipeline guardado (Ahora cargará sin errores)
pipeline = joblib.load('pipeline_final.pkl')

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/predecir', methods=['POST'])
def predecir():
    errores = []
    prediccion = None

    try:
        year         = request.form.get('year', '').strip()
        km_driven    = request.form.get('km_driven', '').strip()
        fuel         = request.form.get('fuel', '').strip()
        seller_type  = request.form.get('seller_type', '').strip()
        transmission = request.form.get('transmission', '').strip()
        owner        = request.form.get('owner', '').strip()
        mileage      = request.form.get('mileage', '').strip()
        engine       = request.form.get('engine', '').strip()
        max_power    = request.form.get('max_power', '').strip()
        seats        = request.form.get('seats', '').strip()

        # Validaciones: campos vacíos
        if not year:         errores.append("El año del vehículo es obligatorio.")
        if not km_driven:    errores.append("Los kilómetros recorridos son obligatorios.")
        if not fuel:         errores.append("El tipo de combustible es obligatorio.")
        if not seller_type:  errores.append("El tipo de vendedor es obligatorio.")
        if not transmission: errores.append("La transmisión es obligatoria.")
        if not owner:        errores.append("El propietario es obligatorio.")
        if not mileage:      errores.append("El rendimiento de combustible es obligatorio.")
        if not engine:       errores.append("La cilindrada del motor es obligatoria.")
        if not max_power:    errores.append("La potencia máxima es obligatoria.")
        if not seats:        errores.append("El número de asientos es obligatorio.")

        if not errores:
            # Convertir a tipos de datos correctos
            year      = int(year)
            km_driven = int(km_driven)
            mileage   = float(mileage)
            engine    = float(engine)
            max_power = float(max_power)
            seats     = float(seats)

            # Validaciones de rango
            if year < 1990 or year > 2024:
                errores.append("El año debe estar entre 1990 y 2024.")
            if km_driven < 0:
                errores.append("Los kilómetros recorridos no pueden ser negativos.")
            if mileage < 0:
                errores.append("El rendimiento de combustible no puede ser negativo.")
            if engine <= 0:
                errores.append("La cilindrada del motor debe ser mayor a 0.")
            if max_power <= 0:
                errores.append("La potencia máxima debe ser mayor a 0.")

        if not errores:
            # Estructurar el DataFrame para el pipeline
            datos = pd.DataFrame([{
                'year':         year,
                'km_driven':    km_driven,
                'fuel':         fuel,
                'seller_type':  seller_type,
                'transmission': transmission,
                'owner':        owner,
                'mileage':      mileage,
                'engine':       engine,
                'max_power':    max_power,
                'seats':        seats
            }])

            # Generar predicción limpia (Solo en INR)
            resultado = pipeline.predict(datos)[0]
            prediccion = f"{resultado:,.0f} INR"

    except ValueError:
        errores.append("Verifica que los campos numéricos tengan valores válidos.")
    except Exception as e:
        errores.append(f"Error al generar la predicción: {str(e)}")

    return render_template('index.html',
                           prediccion=prediccion,
                           errores=errores,
                           form_data=request.form)

if __name__ == '__main__':
    # Para pruebas locales puedes usar el puerto 8080. 
    # (Render ignorará esto y asignará su propio puerto automáticamente).
    app.run(debug=False, port=8080)