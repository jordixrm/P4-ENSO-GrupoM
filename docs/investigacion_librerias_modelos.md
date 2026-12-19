# Investigación de librerías de modelos predictivos

Grupo M: Jordi, Xabi, Breogan y Sergio. Historia de usuario #2, tarea #32.

El objetivo es predecir la demanda eléctrica real a partir de una serie temporal con un dato cada 5 minutos. Para ello comparamos varias librerías de Python que permiten crear modelos predictivos, elegimos al menos dos y comparamos los modelos obtenidos.

## Librerías analizadas

| Librería | Ventajas | Desventajas |
|---|---|---|
| *scikit-learn* | Es la librería de aprendizaje automático más usada en Python. Tiene muchos modelos (regresión lineal, árboles, bosques aleatorios…) con la misma forma de uso (`fit` y `predict`), y además incluye las métricas MAE, MAPE y RMSE. Es ligera, fácil de instalar y tiene muy buena documentación. | No está pensada para series temporales: hay que construir a mano las variables de entrada (por ejemplo, los valores anteriores o retardos) y vigilar que el entrenamiento y el test no se mezclen. |
| *statsmodels* | Incluye los modelos clásicos de series temporales (suavizado exponencial Holt-Winters, ARIMA, SARIMA) y trabaja directamente con la serie y sus fechas. Estima automáticamente los parámetros y permite ver su valor, lo que facilita describir el modelo. | Su interfaz es menos uniforme que la de scikit-learn. Con estacionalidades largas (muchos datos por periodo) el ajuste es más lento, y los avisos de convergencia son difíciles de interpretar. |
| *Prophet* (Meta) | Diseñada para series con estacionalidad diaria, semanal y anual y con festivos. Se usa con muy pocas líneas de código. | Hay que instalar dependencias pesadas (como cmdstan), que a veces fallan en Windows. Funciona como una caja negra y su desarrollo está menos activo. |
| *TensorFlow / Keras* | Permite redes neuronales recurrentes (LSTM) capaces de aprender patrones complejos. | Es muy pesada de instalar, necesita mucho tiempo de entrenamiento y ajuste de hiperparámetros, y es difícil explicar sus resultados. Es demasiado para el tiempo de un sprint. |

## Librerías elegidas: scikit-learn y statsmodels

Elegimos *scikit-learn* y *statsmodels* porque:

- Son ligeras y se instalan sin problemas con `pip install -r requirements.txt` en cualquier sistema operativo.
- Son las más usadas y documentadas, así que cualquier miembro del equipo puede entender y mantener el código.
- Cada una aporta un enfoque distinto, lo que permite comparar dos tipos de modelo: aprendizaje automático (scikit-learn) y modelos estadísticos clásicos de series temporales (statsmodels).
- Las dos permiten obtener los hiperparámetros del modelo para mostrarlos en la interfaz, como pide la historia de usuario.

Prophet y TensorFlow se descartan por su instalación complicada y porque no aportan lo suficiente para el tiempo disponible.

## Modelos implementados

### 1. Regresión lineal con retardos (scikit-learn)

Archivo: `src/modelo_regresion.py`.

Predice cada valor de demanda como una combinación lineal de los **12 valores anteriores** (la última hora, ya que hay un dato cada 5 minutos). Se entrena solo con el conjunto de entrenamiento y, para predecir el test, usa los valores reales anteriores de cada momento.

- Hiperparámetros principales: número de retardos (12, se puede cambiar en la interfaz) y término independiente (`fit_intercept=True`).
- Ventaja: muy rápido y fácil de interpretar (cada coeficiente indica el peso de cada retardo).
- Limitación: solo predice un paso por delante, porque necesita conocer los valores anteriores.

### 2. Holt-Winters (statsmodels)

Archivo: `src/modelo_holtwinters.py`.

Suavizado exponencial triple: separa la serie en **nivel**, **tendencia** y **estacionalidad** y las proyecta hacia el futuro. Predice todo el periodo de test de una vez, sin usar ningún dato del test.

- Configuración: tendencia aditiva **amortiguada** y estacionalidad aditiva **semanal** (2016 pasos de 5 minutos). Para que el entrenamiento sea rápido se usan las últimas 4 semanas del entrenamiento.
- Hiperparámetros estimados automáticamente: alpha (nivel), beta (tendencia), gamma (estacionalidad) y phi (amortiguación).
- Decisión de diseño: la primera versión usaba tendencia no amortiguada y estacionalidad diaria. Al predecir un mes, la tendencia se proyectaba sin límite y el error de test se disparaba (MAPE del 935 %). Comparamos seis variantes y elegimos la de tendencia amortiguada con estacionalidad semanal, que bajó el error al 11 %.

## Comparación de resultados

Datos: `Dataset_Prevision_Demanda.csv`. Test: el último mes (8928 filas). Entrenamiento: todos los datos anteriores (105 120 filas).

| Modelo | Conjunto | MAE (MW) | MAPE (%) | RMSE (MW) |
|---|---|---|---|---|
| Regresión lineal con retardos | Entrenamiento | 126,31 | 0,47 | 181,77 |
| Regresión lineal con retardos | Test | **121,75** | **0,38** | **158,13** |
| Holt-Winters | Entrenamiento | 85,75 | 0,29 | 111,36 |
| Holt-Winters | Test | 3627,04 | 10,95 | 4050,00 |

Con un test más corto (`Dataset_Optimizacion_Demanda.csv`, 3 meses de entrenamiento y 1 semana de test), Holt-Winters baja a un MAPE de test del 3,27 % y la regresión se mantiene en el 0,40 %.

**Conclusión:** la regresión lineal con retardos tiene un error de test mucho menor porque en cada paso usa la demanda real de la hora anterior, es decir, predice solo 5 minutos por delante. Holt-Winters tiene menos error en entrenamiento, pero predice todo el periodo de test de golpe, así que su error crece cuanto más largo es el test. Por eso conviene elegir el modelo según el uso: la regresión para predicciones a muy corto plazo y Holt-Winters cuando hay que prever varios días sin conocer los datos reales.

## Referencias

- scikit-learn, `LinearRegression`: https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html
- scikit-learn, métricas de regresión: https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics
- statsmodels, `ExponentialSmoothing`: https://www.statsmodels.org/stable/generated/statsmodels.tsa.holtwinters.ExponentialSmoothing.html
- Prophet: https://facebook.github.io/prophet/
- TensorFlow / Keras: https://www.tensorflow.org/guide/keras
- Hyndman y Athanasopoulos, *Forecasting: Principles and Practice*, capítulo 8 (suavizado exponencial): https://otexts.com/fpp3/expsmooth.html
