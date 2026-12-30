# Building the Probe-or-Step manuscript

[Shared series layout](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/paper/README.md) · [Local style](series.sty) · [Study 02](main.pdf)

Keep a local copy of the shared style so the article builds independently. From the repository root, use pdfLaTeX with the packages listed in the style file.

```bash
cd paper
pdflatex -halt-on-error -interaction=nonstopmode main.tex
pdflatex -halt-on-error -interaction=nonstopmode main.tex
```

Use the [local sweep](../sweep/README.md) for the numerical figure and the verified MicroDuck assets for the rendered frames. Follow the shared layout guide for style changes, reciprocal links and independent build checks. The study date and the scientific record stay separate from the layout revision.
