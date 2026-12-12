# Building the manuscript

Run the following commands from the repository root with pdfLaTeX and the AMS, Latin Modern, booktabs, microtype and hyperref packages installed.

```sh
cd paper
export SOURCE_DATE_EPOCH=1797033600
export TZ=Etc/GMT-7
pdflatex -halt-on-error -interaction=nonstopmode manuscript.tex
pdflatex -halt-on-error -interaction=nonstopmode manuscript.tex
```

The manuscript embeds its references. [references.bib](references.bib) supplies the same entries for reuse. No separate BibTeX step is necessary.

The committed PDF uses A4 paper, an 11-point AMS article class, embedded fonts and five pages. Its tables contain all curve coefficients, point coordinates, terminal abscissas, search fractions and timings. The recursive prime proofs are in the two standalone Python certificates. A different TeX distribution can change the binary PDF hash.

With the same pdfTeX toolchain, timestamp, timezone and source, the PDF can be rebuilt in a different checkout directory without changing its SHA-256 digest. The trailer identifier is derived from the TeX source rather than the absolute path. The archived build used UTC+07:00. Set `TZ=Etc/GMT-7` to reproduce that timezone on Linux.
