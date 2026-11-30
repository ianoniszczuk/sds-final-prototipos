# Veredicto — epidemia SIR con partículas móviles

## En una frase

La idea funciona y es la más segura de defender, pero es la menos original: el efecto es grande, robusto y tiene teoría exacta en los dos extremos, y justamente por eso alguien ya lo publicó casi igual en 2019.

## ¿La movilidad cambia el resultado?

**Sí, y mucho.** Con R₀ teórico fijo en 3 (k = 2, D_r·τ = 1, N = 10 000, 40 realizaciones por punto):

- El tamaño final pasa de 0,003 (quietos) a 0,94 (bien mezclados). La mitad se cruza en v\* = vτ/r ≈ 4.
- El umbral de vacunación simulado pasa de 0 (v\* ≤ 2) a 0,14 (v\* = 3), 0,52 (v\* = 8) y 0,645 (v\* = 150). La fórmula da 0,667; el control bien mezclado, medido con el mismo criterio, da 0,646.
- La fórmula 1 − 1/R₀ vale, dentro del error del prototipo, desde v\* ≈ 50.
- Corregir R₀ por la movilidad no la arregla: en v\* = 3 el primer infectado contagia a 2,3 personas, la fórmula con ese número daría 0,56 y el umbral simulado es 0,14.

Figuras: `figuras/fig1_curvas_SIR.png`, `fig2_tamano_final_vs_movilidad.png`, `fig3_umbral_vacunacion_k2_Dr1.png` (y `_k6_Dr1`), `fig4_R0_empirico.png`. Detalle y contraste con la hipótesis en `BITACORA.md`.

## Respuestas a lo que pedía cuestionar

**¿Cómo se calcula R₀?** R₀ = β·ρ·π·r²/γ. No depende de v (`DERIVACION_R0.md`). Eso hace limpia la comparación: se varía v y nada más.

**¿Cómo evitar que las extinciones al azar ensucien el tamaño final?** I₀ = 10, mediana y cuartiles en vez de promedio, y tamaño final medido sobre los susceptibles iniciales. En el prototipo la dispersión entre realizaciones es chica salvo en el cruce.

**¿v principal y p secundario, o al revés?** v principal. Es la variable que responde la pregunta y da la figura central con una sola curva. p es un barrido interno para obtener un número (el umbral) por cada v. Al revés, el trabajo sería "verificar 1 − 1/R₀ por simulación", que es más pobre.

**¿Alcanza la pregunta de la movilidad para que no sea "otro SIR más"?** A medias. Ver "Originalidad".

## ¿Depende de parámetros elegidos a mano?

La **existencia** del efecto no: los dos extremos son exactos (campo medio arriba, contactos fijos abajo) y todas las variantes probadas llegan al mismo valor a movilidad alta.

La **ubicación** del cruce sí: entre v\* = 1,8 y 6,6 según k, R₀ y el ruido angular. Y el **tamaño** del efecto depende de k: con k = 12 el caso quieto ya tiene 40 % de epidemia. Eligiendo k grande el trabajo se queda sin contraste. Hay que presentar k como parámetro fijo declarado y mostrar al menos una variante.

## Lo que no se llegó a comprobar

- Si el cruce es una transición de fase con movilidad crítica (el salto se afila al pasar de N = 10 000 a 40 000, pero son solo dos tamaños).
- Convergencia en Δt fuera del control bien mezclado.
- Período infeccioso fijo, volumen excluido, paredes.
- El efecto no monótono que reporta Rodríguez et al. (2019). Acá la curva salió monótona.
- Qué combinación de v, D_r y k hace colapsar las curvas.

## Riesgos de llevarlo al final

1. **Tema muy visto.** Los profesores pueden haber visto varios SIR con partículas. Lo que lo distingue es la pregunta cuantitativa y la comparación contra teoría sin parámetros libres; hay que abrir con eso y no con "simulo una epidemia".
2. **Resultado previsible.** Que más mezcla acerque al campo medio se puede anticipar sin simular. El contenido está en los números (desde qué movilidad vale, cuánto baja el umbral) y en que R₀ > 1 no alcanza.
3. **Ya está publicado en lo esencial.** Rodríguez, Ghanbarnejad y Eguíluz (2019) estudian el umbral epidémico contra la velocidad en un SIR de partículas, con los mismos dos límites. No miran vacunación ni 1 − 1/R₀. Si un profesor lo conoce, el trabajo queda como una extensión.
4. **Motor simple.** Partículas sin interacción de fuerzas: usa cell index method y agentes off-lattice, nada de dinámica molecular ni integradores. Puede parecer poco para un final. El prototipo entero corre en minutos.
5. **Dos semanas sobran**, lo que es bueno para el riesgo y malo si esperan más ambición. Extensiones posibles sin agregar parámetros de control: escalado con N para caracterizar la transición, o el colapso de curvas.

## Temas teóricos que pueden preguntar en la clase oral

- **Cell index method:** complejidad O(N) contra O(N²), elección del tamaño de celda (≥ r), condiciones periódicas, por qué alcanza con las celdas vecinas.
- **Agentes off-lattice y Vicsek:** el modelo original, el ruido, el parámetro de orden, la transición orden–desorden; qué queda del modelo al sacar el alineamiento (caminata persistente, coeficiente de difusión efectivo v²/(2D_r)).
- **Paso temporal:** criterio para elegir Δt, por qué se usa 1 − exp(−βnΔt) y no βnΔt, orden de actualización (sincrónico), error de discretización. Diferencia con una simulación dirigida por eventos (Gillespie sería el análogo).
- **Autómatas celulares:** el SIR en grilla como autómata probabilístico y su relación con este modelo en el límite quieto; percolación.
- **Modelo SIR:** ecuaciones de Kermack–McKendrick, derivación de R₀, del umbral y de la ecuación de tamaño final; hipótesis de campo medio.
- **Percolación:** grafo geométrico aleatorio, umbral k_c ≈ 4,5 en 2D, por qué el caso quieto es un problema de percolación.
- **Análisis de resultados:** realizaciones independientes, barras de error, mediana contra promedio en distribuciones bimodales, efectos de tamaño finito, criterio de estado final.
- **Adimensionalización:** por qué alcanza con R₀, k, v\* y D_r·τ.

## Comparación con la idea de las hormigas

La sesión de hormigas todavía no tenía resultados cuando escribí esto (solo modelo e hipótesis en `FINAL/hormigas/BITACORA.md`), así que comparo los planteos, no los resultados.

| | Epidemia | Hormigas |
|---|---|---|
| Parámetro de control | uno (v\*), más p como barrido interno | uno (η o p) |
| Parámetros fijos con efecto sobre la conclusión | 3 (R₀, k, D_r·τ) | muchos más: N, v, λ, depósito, q₁, q₂, d₁, d₂, θ, y la geometría de los sensores |
| Teoría contra la que comparar | exacta en los dos extremos, sin parámetros libres | cotas (óptimo teórico, piso sin feromona), sin curva teórica |
| ¿El fenómeno aparece seguro? | sí, ya apareció y es robusto | hipótesis; la propia bitácora de hormigas anota que puede no haber máximo (P4) o depender del ángulo entre fuentes (P3) |
| Originalidad | baja | media-alta para la cursada |
| Riqueza del motor | baja (sin fuerzas ni campo) | mayor (campo de feromona en grilla acoplado a agentes) |
| Costo de cómputo | minutos | más alto, hay que llegar a un estacionario |
| Relación con el TP2 | cell index method, Vicsek sin alineamiento | Vicsek, susceptibilidad χ |

- **Más defendible: epidemia.** Cada número del plan tiene significado físico, hay un control que tiene que dar la teoría, y la conclusión ya está comprobada.
- **Más riesgosa: hormigas.** El resultado central es una hipótesis y depende de bastantes elecciones a mano, que es lo que no te convence. El tema no se puede cambiar después de acordado.
- **Más original: hormigas**, por bastante.

Mi lectura: en defendibilidad y riesgo la epidemia es mejor; en interés y originalidad es peor. Si el prototipo de hormigas muestra el máximo y sobrevive a cambiar la geometría, me quedaría con hormigas. Si el máximo no aparece o depende del ángulo entre fuentes, la epidemia es un plan B sólido y listo para presentar.

## Bibliografía

Verificadas (existencia y datos de publicación; contenido leído donde se indica):

- Kermack, W. O. y McKendrick, A. G. (1927). "A contribution to the mathematical theory of epidemics". *Proc. R. Soc. Lond. A* 115(772), 700–721. DOI 10.1098/rspa.1927.0118. Verificada la cita; no leí el texto original.
- Rodríguez, J. P., Ghanbarnejad, F. y Eguíluz, V. M. (2019). "Particle velocity controls phase transitions in contagion dynamics". *Scientific Reports* 9, 6463. arXiv:1810.07169. **Leído** (modelo y resultados): SIR con partículas en línea recta, recuperación en un paso; umbral epidémico contra velocidad; campo medio a velocidad alta y percolación (⟨k⟩_c ≈ 4,52) en reposo; umbral máximo cerca de v ≈ 0,5·d. No tratan vacunación. **Es el antecedente más cercano.**
- Buscarino, A., Fortuna, L., Frasca, M. y Latora, V. (2008). "Disease spreading in populations of moving agents". *EPL* 82, 38002. arXiv:0707.1673. **Leído**: caminantes al azar con saltos largos, SIR; umbral de campo medio 1/(πr²ρ); pocos saltos alcanzan para bajar el umbral al de campo medio.
- González, M. C. y Herrmann, H. J. (2004). "Scaling of the propagation of epidemics in a system of mobile agents". *Physica A* 340(4), 741–748. arXiv:cond-mat/0402443. Verificada la cita y el resumen; no leí el texto.
- Peruani, F. y Sibona, G. J. (2008). "Dynamics and steady states in excitable mobile agent systems". arXiv:0806.2308. Verificado el preprint y el resumen (SIRS con agentes móviles, ecuaciones de campo medio). La cita *Phys. Rev. Lett.* 100, 168103 la tomé de trabajos que lo citan; no vi la página de la revista.
- Norambuena, A., Valencia, F. J. y Guzmán-Lastra, F. (2020). "Understanding contagion dynamics through microscopic processes in active Brownian particles". *Scientific Reports* 10, 20845. Verificada la cita y el resumen (modelo SI, tasa de contagio derivada de parámetros microscópicos); no leí el texto.

No verificadas o verificadas a medias:

- **Video de Primer, "Epidemic, Endemic, and Eradication Simulations".** Existe un video con ese título en YouTube y un agregador de terceros lo atribuye al canal Primer, pero no pude confirmar canal ni fecha en la página de YouTube. Tampoco vi el contenido.
- **Ecuación de tamaño final A = 1 − exp(−R₀A).** La derivé (ver `DERIVACION_R0.md`) y el control la reproduce numéricamente; no verifiqué en qué página del trabajo de 1927 aparece.
- **Umbral de percolación de discos en 2D, k_c ≈ 4,51.** El valor 4,52 figura en el texto de Rodríguez et al.; no fui a la fuente primaria.
- **Sin cita:** que el SIR quieto equivale a un problema de percolación es un resultado conocido (lo recuerdo asociado a Grassberger, 1983), pero no verifiqué esa referencia. No la cites sin chequearla.
