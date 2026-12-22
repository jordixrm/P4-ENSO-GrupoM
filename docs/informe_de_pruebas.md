# Informe de pruebas

**Fecha:** 22/12/2026

**Quién ha hecho las pruebas:**

- Jordi: casos manuales 1 a 16, ejecutados con un script y respuestas preparadas (ver el plan de pruebas).
- Breogán Piñeiro: repaso a mano de los casos 1, 2, 7, 9, 10, 12, 13 y 16, y ejecución de pytest.

## Pruebas automáticas

Comando: `python -m pytest`, en la rama `develop`, en Windows con Python 3.13.

Resultado: **76 pruebas pasan, 0 fallan.**

## Pruebas manuales

- Casos del plan (1 a 16): los 16 pasan, dos de ellos (6 y 12) después de corregir un fallo.
- Repaso a mano (8 casos): **[8] bien, [0] mal.**

## Fallos encontrados

| Fallo | Arreglo |
|---|---|
| Con un número de días de test enorme no se avisaba en la ventana, y en la consola una ventana así cerraba el programa | Se comprueba el tamaño antes de calcular la fecha y se avisa de que no hay datos suficientes |
| En la gráfica «Las tres», la demanda prevista tapaba la real | La prevista se dibuja con línea discontinua |
| En Windows, las pruebas de ventanas fallaban al azar al abrir Tkinter (TclError) | Las pruebas comparten una sola raíz de Tkinter |

## Conclusión

Lista para la release v2.0: pasan las 76 pruebas automáticas y los casos manuales repasados.
