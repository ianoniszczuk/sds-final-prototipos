# Guía para agentes

Este archivo es para cualquier agente de código (Claude Code, Codex, Cursor u otro) que trabaje en este repositorio. Leelo completo antes de tocar nada.

## Qué es este repositorio

El TP Final de Simulación de Sistemas (ITBA, 2026 Q2). El tema ya está elegido y acordado con la cátedra: una colonia de hormigas con dos fuentes de comida, y la pregunta es cuál es la probabilidad de explorar óptima según la posición y la calidad de las fuentes. El tema no se puede cambiar.

Todo está en la carpeta `hormigas/`, en la rama `hormigas`, que es la única. Los temas descartados (tribus y epidemia) están archivados en las etiquetas `archivo/tribus` y `archivo/epidemia`; no trabajes sobre ellos.

En `hormigas/` conviven dos cosas:

- **La consigna del trabajo**, `CONSIGNA.md`. Es lo que hay que implementar. El motor definitivo se escribe de cero, con el estilo de los TPs de la cursada.
- **Un prototipo en Python de un modelo anterior** (`motor2.py`, `hormigas.py` y sus scripts). Usa feromonas en grilla y una segunda fuente que aparece después. Es referencia, no base del motor: sus resultados no valen para el modelo de la consigna.

## Qué leer

Dentro de `hormigas/`, en este orden:

1. `CONSIGNA.md`: sistema, modelo, parámetros, observables y puntos a resolver. La última sección lista lo propuesto que falta confirmar con la cátedra.
2. `LEEME.md`: cómo arrancar el motor definitivo y mapa de archivos del prototipo.
3. `PLAN_ACORDADO.md` y `pizarron/`: transcripción y fotos del pizarrón. Si no coinciden con la consigna, vale la consigna.
4. `BITACORA.md`: historia de las decisiones.
5. Solo si necesitás el prototipo: `VEREDICTO.md` antes que el motor. El veredicto dice qué reglas son del modelo y cuáles se agregaron para que funcione. `PLAN_PIZARRON.md` y `PROMPT.md` son del prototipo y están superados.

El contexto de la materia está en `docs/modalidad_final.pdf`.

## Qué pide la cátedra

El plan de trabajo se presenta en el pizarrón, sin computadora, y tiene cinco partes: **sistema, modelo, parámetros (fijos y variables), observables y conclusión**. Una vez acordado, el tema no se puede cambiar.

Los profesores piden:

- Partir de una pregunta del tipo "injerencia de X sobre Y".
- Pocas variables, para que se entienda qué significa cada una.
- Apoyarse en las metodologías de la cursada: autómatas celulares, agentes off-lattice (Vicsek), cell index method, dinámica molecular por eventos y por paso temporal, medios granulares y dinámica peatonal.

## Cómo trabajar

**Idioma.** Escribí en español, con ortografía completa: documentos, comentarios y mensajes de commit. Los identificadores de código quedan como están.

**Hipótesis antes que resultados.** Antes de correr un experimento nuevo, escribí en `BITACORA.md` qué esperás ver. Después anotá si se cumplió. Si la hipótesis se escribe mirando el resultado, ya no se puede decir con honestidad que se cumplió.

**Cada número con su respaldo.** Todo valor que escribas en un documento tiene que salir de una tabla o archivo de datos del repositorio, y tenés que nombrarlo. Indicá siempre cuántas realizaciones (semillas) hay detrás y cuánto duró la corrida. Con 4 semillas, un máximo puede ser ruido: decilo.

**Separá lo visto de lo supuesto.** Distinguí "lo medí", "lo estimo" y "no lo comprobé". `VEREDICTO.md` tiene una sección de cosas no comprobadas; mantenela al día.

**No agregues parámetros sin avisar.** Cada parámetro nuevo es una pregunta más de la cátedra. Si una regla o un parámetro hace falta y no está en `CONSIGNA.md`, agregalo a su sección de cosas propuestas sin confirmar y explicá por qué.

**Cuidado con los parámetros de escenario.** Un resultado que depende de distancias o calidades elegidas a mano vale poco. Buscá el grupo adimensional que manda y comprobá que el resultado se sostiene al cambiar la escala.

**Mirá antes de barrer.** Antes de lanzar un barrido de parámetros, generá una animación o una serie temporal de un caso y comprobá que el sistema hace lo que creés. Un barrido sobre un motor mal entendido produce tablas prolijas y falsas.

**Controles.** Todo resultado se compara contra un caso de control (por ejemplo, una sola fuente, o la población bien mezclada) y, si existe, contra la curva teórica.

**No reescribas la historia.** `BITACORA.md` es un registro: agregá entradas al final con la fecha, no edites las anteriores. Si un resultado viejo quedó superado, decilo en la entrada nueva.

**Cambios chicos.** No refactorices ni "mejores" el motor si no te lo pidieron. Un cambio en el motor invalida las tablas ya generadas; si lo hacés, volvé a generar los datos que dependen de él o marcá cuáles quedaron viejos.

## Cómo correr

El prototipo trae un `requirements.txt` en `hormigas/`. Desde esa carpeta:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Los comandos del prototipo están en `LEEME.md`. Cuando exista el motor definitivo, sus comandos van en ese mismo archivo.

Los barridos largos usan todos los núcleos y pueden tardar de minutos a horas. Lanzalos en segundo plano y guardá la salida en `hormigas/datos/`.

## Qué no se sube

- Entornos virtuales (`.venv/`) y cachés.
- Videos grandes. El repositorio incluye a lo sumo uno liviano por motor; los demás se regeneran con el script indicado en `LEEME.md`.
- Archivos de más de 50 MB.

## Antes de dar algo por terminado

- El chequeo rápido indicado en `LEEME.md` corre sin errores.
- Los números del documento coinciden con las tablas.
- `CONSIGNA.md` y `LEEME.md` dicen lo mismo que los datos más nuevos.
- Hay una entrada nueva en `BITACORA.md`.
