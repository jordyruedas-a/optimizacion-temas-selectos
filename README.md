# Temas Selectos de Optimización

Código de las tareas 1-4 y del PIA de la materia (FIME, 6.º semestre).


<!-- demo -->
## Así se ve

`python run_all.py` ejecuta las cuatro tareas y genera las figuras. Estas son algunas (las capturas se generaron al ejecutar el proyecto; en el repositorio solo está el código):

| Tarea 1 · Mochila: métodos y complejidad | Tarea 2 · Rutas (TSP) |
|---|---|
| <img src="docs/media/t1_metodos.png" alt="Comparación de métodos para la mochila"> | <img src="docs/media/t2_tours.png" alt="Rutas encontradas"> |
| **Tarea 3 · Convergencia (GRASP + 2-opt)** | **Tarea 4 · Comparación de metaheurísticas** |
| <img src="docs/media/t3_convergencia.png" alt="Convergencia"> | <img src="docs/media/t4_boxplot.png" alt="Diagrama de cajas de Tabú, ACO y GRASP"> |

Resultado típico en la consola: las tres metaheurísticas (GRASP, Búsqueda Tabú y Colonia de hormigas) alcanzan la mejor distancia conocida (527.4) y se distinguen por la dispersión y el tiempo.
<!-- /demo -->

## Archivos
- `core.py`: funciones y algoritmos de optimización usados en las tareas.
- `run_all.py`: ejecuta las tareas 1-4 y genera resultados y figuras.
- `PIA/fig_pia.py`: figuras del PIA.
- `PIA/contenido_pia.py` y `PIA/build_pia.py`: arman el reporte del PIA.

## Uso
```
python run_all.py
```
Requiere Python 3 y las librerías que importe cada script (numpy, matplotlib, etc.).

Los resultados, figuras y reportes se generan al ejecutar; no se incluyen.

## Licencia
MIT

<!-- instalador -->
## Instalación en una PC nueva (sin Claude ni nada previo)

1. Descarga el repositorio (`Code` → `Download ZIP`, descomprime) o clónalo con `git clone`.
2. Haz doble clic en **`Instalar.bat`**.
3. Espera a que termine: prepara el entorno (Python/Node y librerías si hacen falta) y deja el proyecto listo para usarse.

Si algo falla, el instalador copia solo un **diagnóstico** al portapapeles (versión, sistema y registro de la instalación, sin datos personales). Pégalo en el chat para que te ayuden. El registro completo queda en `instalacion.log`.

Requisitos: Windows 10/11 con internet. Todo lo demás lo instala el propio `Instalar.bat` (usa `winget`).

<!-- readme-completo -->

## Requisitos

- Windows 10 u 11 con conexión a internet (para la primera instalación).
- Python 3.10+ (el instalador lo pone si falta) y las librerías del proyecto en un entorno virtual `.venv`.

## Cómo funciona (diagrama)

```mermaid
flowchart LR
  A[core.py: modelos] --> B[run_all.py]
  B --> C[Graficas matplotlib]
  B --> D[Reporte .docx]
```

## Pruebas

Ejecutar `run_all.py` y comprobar que se generan gráficas y reporte.

## Solución de problemas

- Si `Instalar.bat` falla, pega en el chat el diagnóstico que quedó en el portapapeles (o abre `instalacion.log`).
- Vuelve a ejecutar `Instalar.bat`: es seguro repetirlo, no duplica nada.

## Diagnóstico

El instalador guarda un registro en `instalacion.log` (versión de Windows, pasos y errores) y, si algo falla, lo copia al portapapeles listo para pegar. No incluye contraseñas ni datos personales.
