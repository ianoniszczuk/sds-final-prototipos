# Guía para agentes

Este archivo es para cualquier agente de código (Claude Code, Codex, Cursor u otro) que trabaje en este repositorio. Leelo completo antes de tocar nada.

## Qué es este repositorio

Prototipos de tres temas candidatos para el TP Final de Simulación de Sistemas (ITBA, 2026 Q2). Todavía no se eligió el tema: los prototipos existen para mostrárselos a los profesores y decidir con ellos.

Los prototipos son descartables. Están en Python para iterar rápido. El motor definitivo del tema elegido se escribe después, con el estilo de los TPs de la cursada.

## Ramas

| Rama | Carpeta | Tema | Pregunta |
|---|---|---|---|
| `main` | — | Solo documentación común | — |
| `hormigas` | `hormigas/` | Colonia de hormigas con feromonas | ¿Cuánta exploración individual necesita la colonia para mudarse a una fuente mejor? |
| `tribus` | `tribus/` | Piedra, papel o tijera espacial | ¿Cuánta movilidad destruye la coexistencia de las tres tribus? |
| `epidemia` | `epidemia/` | SIR con partículas móviles | ¿Cuánta movilidad hace falta para que valga 1 − 1/R₀? |

Cada rama parte de `main` y agrega una sola carpeta. No mezcles ramas entre sí: se comparan por separado. Si cambiás un archivo común (este, `README.md`, `docs/`), hacelo en `main` y después llevá el cambio a las tres ramas con `git merge main`.

## Qué leer para entender un tema

Dentro de la carpeta del tema, en este orden:

1. `LEEME.md`: mapa de archivos y comandos para correr.
2. `VEREDICTO.md`: qué mostró el prototipo, qué no se comprobó y qué riesgos tiene.
3. `PLAN_PIZARRON.md`: sistema, modelo, parámetros, observables y conclusión esperada.
4. `BITACORA.md`: historia de las decisiones, hipótesis y bibliografía verificada.
5. `PROMPT.md`: el encargo original con el que se arrancó el prototipo.
6. El motor (un solo archivo `.py`, nombrado en `LEEME.md`).

No abras el motor antes que el veredicto. El veredicto te dice qué reglas son del modelo y cuáles se agregaron para que funcione, y sin eso el código se lee mal.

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

**No agregues parámetros sin avisar.** Cada parámetro nuevo es una pregunta más en el pizarrón. Si una regla o un parámetro hace falta para que el fenómeno aparezca, anotalo en `VEREDICTO.md` como regla agregada y explicá por qué.

**Cuidado con los parámetros de escenario.** Un resultado que depende de distancias o calidades elegidas a mano vale poco. Buscá el grupo adimensional que manda y comprobá que el resultado se sostiene al cambiar la escala.

**Mirá antes de barrer.** Antes de lanzar un barrido de parámetros, generá una animación o una serie temporal de un caso y comprobá que el sistema hace lo que creés. Un barrido sobre un motor mal entendido produce tablas prolijas y falsas.

**Controles.** Todo resultado se compara contra un caso de control (por ejemplo, una sola fuente, o la población bien mezclada) y, si existe, contra la curva teórica.

**No reescribas la historia.** `BITACORA.md` es un registro: agregá entradas al final con la fecha, no edites las anteriores. Si un resultado viejo quedó superado, decilo en la entrada nueva.

**Cambios chicos.** No refactorices ni "mejores" el motor si no te lo pidieron. Un cambio en el motor invalida las tablas ya generadas; si lo hacés, volvé a generar los datos que dependen de él o marcá cuáles quedaron viejos.

## Cómo correr

Cada rama trae un `requirements.txt` dentro de la carpeta del tema. Desde esa carpeta:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Los comandos de cada prototipo están en su `LEEME.md`. Corré primero el chequeo rápido que ahí se indica, antes de cualquier barrido.

Los barridos largos usan todos los núcleos y pueden tardar de minutos a horas. Lanzalos en segundo plano y guardá la salida en `datos/`, `data/` o `resultados/`, según la rama.

## Qué no se sube

- Entornos virtuales (`.venv/`) y cachés.
- Videos grandes. Cada rama incluye a lo sumo uno liviano; los demás se regeneran con el script indicado en `LEEME.md`.
- Archivos de más de 50 MB.

## Antes de dar algo por terminado

- El chequeo rápido de la rama corre sin errores.
- Los números del documento coinciden con las tablas.
- `VEREDICTO.md` y `PLAN_PIZARRON.md` dicen lo mismo que los datos más nuevos.
- Hay una entrada nueva en `BITACORA.md`.
