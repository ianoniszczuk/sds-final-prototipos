# Prototipos para el TP Final — Simulación de Sistemas (ITBA, 2026 Q2)

Tres temas candidatos, cada uno con un prototipo en Python que comprueba si el fenómeno aparece. Cada tema vive en su propia rama.

| Rama | Tema | Pregunta | Metodología de la materia | Estado del prototipo |
|---|---|---|---|---|
| [`hormigas`](../../tree/hormigas) | Colonia de hormigas con feromonas | ¿Cuánta exploración individual necesita una colonia para mudarse a una fuente de comida mejor? | Agentes off-lattice con rapidez constante, campos en grilla, paso temporal fijo | La comida acumulada en 120 min tiene un máximo a exploración intermedia (10 semillas): +32 % si la fuente nueva es 4 veces mejor y ×2,5 si es 8 veces mejor. Falta barrer el tamaño de la colonia y otros parámetros fijos. |
| [`tribus`](../../tree/tribus) | Piedra, papel o tijera espacial | ¿Cuánta movilidad destruye la coexistencia de tres tribus? | Autómata celular estocástico | La transición aparece. El umbral se corre con el tamaño de la grilla y no coincide con el valor publicado (posible diferencia de convención, sin confirmar). |
| [`epidemia`](../../tree/epidemia) | Epidemia SIR con partículas móviles | ¿Cuánta movilidad hace falta para que valga la fórmula de inmunidad de rebaño? | Agentes off-lattice, cell index method | A igual R₀, el tamaño final pasa de 0,003 a 0,94 con la movilidad. Hay un antecedente publicado muy cercano. |

## Cómo verlo

```bash
git switch hormigas
```

En la carpeta del tema, empezar por `LEEME.md` y `VEREDICTO.md`. El plan para presentar está en `PLAN_PIZARRON.md`.

## Contenido de cada rama

- `LEEME.md`: mapa de archivos y cómo correr.
- `VEREDICTO.md`: qué mostró el prototipo, qué no se comprobó, riesgos y temas teóricos relacionados.
- `PLAN_PIZARRON.md`: sistema, modelo, parámetros, observables y conclusión esperada.
- `BITACORA.md`: registro del desarrollo, con las hipótesis escritas antes de cada experimento.
- El motor, los scripts de barrido y análisis, los datos y las figuras.

## Trabajar con agentes

[`AGENTS.md`](AGENTS.md) explica a un agente de código cómo entender el repositorio y cómo trabajar en él. Claude Code lo carga solo a través de `CLAUDE.md`.

La modalidad del final está en [`docs/modalidad_final.pdf`](docs/modalidad_final.pdf).
