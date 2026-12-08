# TP Final — Simulación de Sistemas (ITBA, 2026 Q2)

**Tema: colonia de hormigas con dos fuentes de comida.** Dadas las posiciones de las fuentes y sus calidades, ¿cuál es la probabilidad de explorar óptima?

El trabajo a desarrollar está en [`hormigas/CONSIGNA.md`](hormigas/CONSIGNA.md). El tema quedó acordado con la cátedra y no se puede cambiar.

## Por dónde empezar

1. [`hormigas/CONSIGNA.md`](hormigas/CONSIGNA.md): sistema, modelo, parámetros, observables y puntos a resolver. La última sección lista lo que falta confirmar con la cátedra.
2. [`hormigas/LEEME.md`](hormigas/LEEME.md): cómo arrancar el motor definitivo y qué quedó del prototipo.
3. [`hormigas/PLAN_ACORDADO.md`](hormigas/PLAN_ACORDADO.md) y `hormigas/pizarron/`: transcripción y fotos del pizarrón.

## Estado

- La consigna está escrita. Faltan fijar I₀, λ, λ̃, α, τ, dt y T_sim.
- El motor definitivo no está empezado.
- En `hormigas/` hay un prototipo en Python de un modelo anterior (feromonas en grilla, segunda fuente que aparece después). Sirve como referencia de valores y de scripts de animación, no como base del motor. Sus documentos son `VEREDICTO.md`, `PLAN_PIZARRON.md` y `BITACORA.md`.

## Ramas

La única rama es `hormigas`. Los otros dos temas que se evaluaron y se descartaron quedaron archivados como etiquetas:

```bash
git switch --detach archivo/tribus
```

```bash
git switch --detach archivo/epidemia
```

## Trabajar con agentes

[`AGENTS.md`](AGENTS.md) explica a un agente de código cómo entender el repositorio y cómo trabajar en él. Claude Code lo carga solo a través de `CLAUDE.md`.

La modalidad del final está en [`docs/modalidad_final.pdf`](docs/modalidad_final.pdf).
