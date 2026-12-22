# Comparativa: pickle frente a joblib para guardar modelos

Para guardar y cargar los modelos predictivos de la aplicación hemos comparado las dos opciones más habituales en Python.

| Aspecto | pickle | joblib |
|---|---|---|
| Instalación | Viene incluido en Python | Se instala con scikit-learn (es una de sus dependencias) |
| Uso | `pickle.dump(obj, f)` / `pickle.load(f)` con el archivo abierto en modo binario | `joblib.dump(obj, ruta)` / `joblib.load(ruta)` directamente con la ruta |
| Objetos con arrays de NumPy grandes | Funciona bien, sobre todo con `protocol=5` | Pensado para arrays grandes: permite leerlos del disco sin cargarlos enteros en memoria (`mmap_mode`) |
| Compresión | No tiene, habría que usar `gzip` aparte | Tiene compresión integrada (`compress=3`, por ejemplo) |
| Documentación de scikit-learn | Válido para uso general | Lo aconseja para modelos grandes o si importa el rendimiento al cargar |
| Seguridad | No es seguro cargar archivos de origen desconocido: pueden ejecutar código | El mismo problema que pickle, porque se basa en él |
| Compatibilidad | Un archivo puede no cargarse con otra versión de Python o de la librería del modelo | Lo mismo: conviene usar las mismas versiones de scikit-learn al guardar y al cargar |

## Prueba con nuestros modelos

Tamaño del archivo al guardar los dos modelos de la aplicación (pickle con sus opciones por defecto):

| Modelo | pickle | joblib | joblib con `compress=3` |
|---|---|---|---|
| Regresión lineal | 1,2 KB | 1,5 KB | 0,9 KB |
| Holt-Winters | 838 KB | 886 KB | 523 KB |

Sin comprimir, joblib ocupa un poco más que pickle; comprimiendo, ocupa menos. En todos los casos se guarda y se carga en menos de 30 ms, así que con estos modelos el tamaño y la velocidad no son decisivos.

## Decisión

Usamos **joblib** (`src/persistencia.py`) porque:

- Su uso es más sencillo, ya que trabaja directamente con la ruta del archivo.
- Tiene compresión integrada, por si en el futuro los modelos ocupan más.
- Está pensado para modelos grandes con arrays de NumPy, y ya se instala con scikit-learn.

Junto al modelo guardamos su **nombre** y sus **métricas**, y al cargar comprobamos que el archivo tiene el formato esperado. Si el archivo no existe, está corrupto o no es un modelo de la aplicación, se lanza un error con un mensaje claro.

Por el problema de seguridad que comparten las dos opciones, solo se deben cargar modelos guardados por la propia aplicación.

## Referencias

- Persistencia de modelos en scikit-learn: https://scikit-learn.org/stable/model_persistence.html
- Documentación de joblib: https://joblib.readthedocs.io/en/stable/user_guide/persistence.html
- Documentación de pickle: https://docs.python.org/3/library/pickle.html