# Building the manuscript

Run the following commands from the repository root with pdfLaTeX and the AMS, Latin Modern, booktabs, microtype and hyperref packages installed.

```sh
cd paper
export SOURCE_DATE_EPOCH=1797033600
pdflatex -halt-on-error -interaction=nonstopmode manuscript.tex
pdflatex -halt-on-error -interaction=nonstopmode manuscript.tex
```

The committed PDF uses A4 paper, an 11-point AMS article class, embedded fonts and five pages. Its tables contain all curve coefficients, point coordinates, terminal abscissas, search fractions and timings. The recursive prime proofs are in the two standalone Python certificates. A different TeX distribution can change the binary PDF hash.
