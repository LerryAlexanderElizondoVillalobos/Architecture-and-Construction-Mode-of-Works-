# Architecture-and-Construction-Mode-of-Works-

Repositorio para arquitectos, constructores y estudiantes de arquitectura y construcción.

## Generar planos 2D desde JSON

Guarda cada plano como un archivo `.json` dentro de `plans/`. GitHub Actions convierte
cada especificación en un SVG editable y un PDF vectorial, y guarda ambos archivos en
`generated/`. El workflow se ejecuta al cambiar JSON en `plans/` o manualmente desde
**Actions → Render 2D plans → Run workflow**.

El formato usa coordenadas con origen en la esquina inferior izquierda. `canvas.width`
y `canvas.height` definen el área de dibujo en las unidades indicadas por `units`. Las
entidades admitidas son `line`, `rect`, `circle` y `text`. Las opciones de estilo son
`stroke`, `fill` (colores `#RRGGBB` o `"none"`) y `stroke_width`, expresadas en unidades
del plano.

El workflow necesita permiso de escritura de contenidos para guardar los archivos
generados. Si la configuración del repositorio restringe los permisos del `GITHUB_TOKEN`,
habilita **Settings → Actions → General → Workflow permissions → Read and write**.

```json
{
  "title": "Vivienda",
  "units": "m",
  "canvas": { "width": 10, "height": 8 },
  "entities": [
    { "type": "rect", "x": 0.2, "y": 0.2, "width": 9.6, "height": 7.6, "stroke": "#202020", "stroke_width": 0.12 },
    { "type": "line", "x1": 5, "y1": 0.2, "x2": 5, "y2": 7.8, "stroke": "#202020", "stroke_width": 0.1 },
    { "type": "text", "x": 1, "y": 4, "size": 0.3, "text": "Sala", "fill": "#111827" }
  ]
}
```

Para generar los archivos localmente, ejecuta `python tools/render_plans.py`. El
workflow no interpreta texto libre ni certifica que un plano cumpla normativa: la
descripción debe convertirse primero en entidades geométricas JSON.
