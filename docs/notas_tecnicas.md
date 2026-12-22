# Notas técnicas para desarrolladores

Guía para mantener y ampliar la aplicación. Para instalarla y usarla, consulta el [README](../README.md).

## Cómo está organizado el código

La lógica (datos y modelos) no depende de la interfaz. Por eso se puede usar desde la ventana, desde la consola y desde las pruebas.

| Parte | Archivos | Qué hace |
|---|---|---|
| Entrada | `main.py` | Abre la ventana, o la consola con `--consola` |
| Datos | `src/data/` | `loader` (carga), `preprocessing` (fechas y valores vacíos), `selection` (columna de demanda) y `splitter` (entrenamiento y test) |
| Modelos | `src/modelo_regresion.py`, `src/modelo_holtwinters.py` | Entrenar, predecir, calcular métricas, dibujar y describir cada modelo |
| Tipo de modelo | `src/modelos.py` | `modulo_del_modelo(info)` devuelve el módulo que sabe usar un modelo ya entrenado |
| Guardado | `src/persistencia.py` | Guardar y cargar modelos en archivos `.joblib` |
| Predicción | `src/prediccion.py` | `predecir_ventana(info, datos)`: curva prevista para todas las fechas de unos datos |
| Visualizador | `src/visualizador.py`, `src/ui/ventana_demanda.py` | Cargar y agrupar la demanda (sin interfaz) y la ventana con las cuatro gráficas |
| Ventana principal | `src/interfaz.py` | Cargar el CSV, crear, consultar y guardar el modelo |
| Consola | `src/ui/console_*.py` | `console_modelos` es el menú principal y llama a los demás |

Recorrido de los datos:

```
CSV → carga → preprocesado → separación → entrenamiento → métricas y gráfica
                                              ↓
                                       archivo .joblib → visualizador de demanda
```

## Formatos comunes

**Datos.** Una vez preprocesados, son un `DataFrame` con índice de fechas y una columna llamada `demanda`.

**Modelo entrenado (`info`).** Es un diccionario. Todos los modelos tienen estos campos, y cada uno añade los suyos:

| Campo | Contenido |
|---|---|
| `modelo` | El objeto entrenado de scikit-learn o statsmodels |
| `columna` | La variable observada |
| `paso_temporal` | El tiempo entre dos datos, como texto |

La regresión añade `retardos` y `columnas`. Holt-Winters añade `periodo_estacional`, `datos_usados`, `desde` y `hasta`.

**Archivo `.joblib`.** Guarda un diccionario con `nombre`, `metricas` (de `Entrenamiento` y de `Test`) e `info`. Al cargarlo se comprueba que tenga esos campos.

> **Seguridad:** abrir un archivo `.joblib` puede ejecutar código. Carga solo modelos guardados por la propia aplicación.

## Cómo añadir un modelo nuevo

1. Crea `src/modelo_<nombre>.py` con una función para entrenar que devuelva `info`, y con las mismas funciones que los otros dos: `predecir_test`, `predecir_entrenamiento`, `calcular_metricas`, `metricas_entrenamiento`, `grafica_prediccion`, `descripcion_modelo` y `descripcion_texto`.
2. Haz que `modulo_del_modelo`, en `src/modelos.py`, lo reconozca por un campo propio de su `info`.
3. Añádelo a `predecir_ventana`, en `src/prediccion.py`.
4. Añádelo a `MODELOS` en `src/interfaz.py` y en `src/ui/console_modelo.py`. En la ventana, indica también cómo se entrena dentro de `crear_modelo`.
5. Añade sus pruebas, incluida la de guardarlo y cargarlo (`tests/test_persistencia.py`).

## Pruebas

```
pip install pytest pytest-cov
python -m pytest
python -m pytest --cov=src
```

El segundo comando ejecuta todas las pruebas, y el tercero muestra además qué parte del código está probada.

| Archivo | Qué prueba |
|---|---|
| `test_basico.py` | Las piezas principales juntas, con el dataset del proyecto |
| `test_datos.py` | Carga del CSV, valores vacíos y separación |
| `test_modelos.py` | Crear modelos, predecir y métricas |
| `test_persistencia.py` | Guardar y cargar los dos modelos y archivos no válidos |
| `test_prediccion.py` | La curva prevista para toda la ventana temporal |
| `test_visualizador.py` | Cargar y agrupar la demanda |
| `test_ventanas.py` | Las ventanas, simulando los clics |
| `test_consola.py` | Los menús de consola, simulando las respuestas |

Para añadir una prueba, crea una función `test_...` en un archivo `tests/test_....py`. No hay que registrarla en ningún sitio. Las pruebas de las ventanas necesitan pantalla.

Las pruebas manuales están en el [plan de pruebas](plan_de_pruebas.md).

## Integración continua

El archivo `.github/workflows/ci.yml` se ejecuta con cada push y cada pull request a `main` y a `develop`:

1. Descarga el código e instala Python 3.12 y las dependencias.
2. Comprueba que el código compila.
3. Ejecuta todas las pruebas y muestra la cobertura.

El servidor no tiene pantalla, así que las pruebas se lanzan con `xvfb-run`, que crea una virtual. Si una prueba falla, el pull request sale en rojo y no se debe integrar hasta arreglarlo.

## Decisiones de diseño

- **La ventana usa el modo `Agg` de matplotlib** (`main.py`). Las gráficas se muestran dentro de nuestras ventanas. Sin esto, matplotlib abre otras ocultas y el programa no termina al cerrar la principal.
- **Los modelos no predicen igual.** La regresión predice cada valor con los datos reales anteriores. Holt-Winters predice todo el periodo de test de golpe, sin verlo, y por eso su error es mayor. La comparación está en la [investigación de modelos](investigacion_librerias_modelos.md).
- **La curva de Holt-Winters en el visualizador** tiene dos partes: hasta el final del entrenamiento, cada valor se predice con los reales anteriores; después, se predice todo sin conocerlos.

## Limitaciones conocidas

- El optimizador de modelos (historia #6) no está implementado.
- El visualizador necesita que el CSV tenga las columnas `Hora`, `Real` y `Programada`.
- La regresión no predice los primeros valores de una ventana, porque necesita los anteriores (con 12 retardos y datos cada 5 minutos, la primera hora).
- Holt-Winters necesita al menos dos semanas de datos y usa como máximo las cuatro últimas del entrenamiento.
- Un modelo guardado puede no funcionar con otra versión de scikit-learn o statsmodels.
- La ventana y la consola cargan el CSV con código distinto (`src/interfaz.py` y `src/data/loader.py`). Convendría unificarlo.
