# Plan de pruebas

## 1. Qué se prueba

- Carga de CSV
- Preprocesado
- Separación en entrenamiento y test
- Creación de modelos
- Guardar y cargar modelos
- Visualizador
- Consola

## 2. Tipos de prueba

- **Automáticas (pytest):** comprueban las funciones del código. Se ejecutan con `python -m pytest` y en GitHub Actions.
- **Manuales:** se usa la aplicación (`python main.py`) con `data/Dataset_Prevision_Demanda.csv` siguiendo la tabla.

## 3. Casos de prueba manuales

| Nº | Qué se prueba | Pasos | Resultado esperado | Resultado | ¿Pasa? |
|----|---------------|-------|--------------------|-----------|--------|
| 1 | Cargar CSV correcto | Cargar CSV > elegir el dataset | Mensaje de éxito, vista previa y número de filas | | |
| 2 | Cargar archivo corrupto | Renombrar una imagen a `.csv` y cargarla | Mensaje de error y la app sigue abierta | | |
| 3 | Crear modelo sin CSV | Abrir la app > Crear modelo | Pide cargar primero un CSV | | |
| 4 | Preprocesar valores vacíos | Borrar valores de Real, cargar y crear el modelo eliminando filas | Indica cuántos vacíos se trataron | | |
| 5 | Letras en días de test | Escribir `abc` en Días de test > Crear modelo | Pide números enteros | | |
| 6 | Separar sin datos suficientes | Días de test = `10000` > Crear modelo | Avisa de que no hay datos suficientes | | |
| 7 | Crear regresión lineal | Cargar dataset, columna Real > Crear modelo | Modelo creado con MAE y MAPE | | |
| 8 | Crear Holt-Winters | Igual, eligiendo Holt-Winters | Modelo creado con MAE y MAPE | | |
| 9 | Guardar modelo | Guardar modelo | Se crea un archivo `.joblib` | | |
| 10 | Cargar modelo | Visualizar demanda > Elegir modelo (el guardado) | Muestra el nombre del modelo | | |
| 11 | Cargar modelo corrupto | Renombrar un `.txt` a `.joblib` y cargarlo | Error claro y la app sigue abierta | | |
| 12 | Visualizador: cuatro gráficas | Cargar CSV y modelo, recorrer las pestañas | Real, Programada, Prevista y las tres juntas | | |
| 13 | Visualizador: granularidad | Elegir 5 minutos, Hora, Día, Semana y Mes | La gráfica se redibuja agrupada | | |
| 14 | Visualizador: columna que falta | Cargar un CSV sin `Programada` | Error que nombra la columna | | |
| 15 | Consola | `python main.py --consola`: cargar, separar y crear los dos modelos | Muestra métricas y descripción sin errores | | |
