# Comparativa: pickle frente a joblib para guardar modelos

Para guardar y cargar los modelos predictivos de la aplicación hemos comparado las dos opciones más habituales en Python.

| Aspecto | pickle | joblib |
|---|---|---|
| Instalación | Viene incluido en Python | Se instala con scikit-learn (es una de sus dependencias) |
| Uso | `pickle.dump(obj, f)` / `pickle.load(f)` con el archivo abierto en modo binario | `joblib.dump(obj, ruta)` / `joblib.load(ruta)` directamente con la ruta |
| Objetos con arrays de NumPy grandes | Funciona, pero es más lento y los archivos ocupan más | Está optimizado para arrays de NumPy: más rápido y archivos más pequeños |
| Compresión | No tiene, habría que usar `gzip` aparte | Tiene compresión integrada (`compress=3`, por ejemplo) |
| Recomendación de scikit-learn | Válido | Es la opción que recomienda la documentación de scikit-learn |
| Seguridad | No es seguro cargar archivos de origen desconocido: pueden ejecutar código | El mismo problema que pickle, porque se basa en él |
| Compatibilidad | Un archivo puede no cargarse con otra versión de Python o de la librería del modelo | Lo mismo: conviene usar las mismas versiones de scikit-learn al guardar y al cargar |

## Decisión

Usamos **joblib** (`src/persistencia.py`) porque:

- Es lo que recomienda scikit-learn para guardar modelos.
- Es más eficiente con los arrays de NumPy que tienen los modelos.
- Su uso es más sencillo, ya que trabaja directamente con la ruta del archivo.

Junto al modelo guardamos su **nombre** y sus **métricas**, y al cargar comprobamos que el archivo tiene el formato esperado. Si el archivo no existe, está corrupto o no es un modelo de la aplicación, se lanza un error con un mensaje claro.

Por el problema de seguridad que comparten las dos opciones, solo se deben cargar modelos guardados por la propia aplicación.

## Referencias

- Persistencia de modelos en scikit-learn: https://scikit-learn.org/stable/model_persistence.html
- Documentación de joblib: https://joblib.readthedocs.io/en/stable/persistence.html
- Documentación de pickle: https://docs.python.org/3/library/pickle.html