# Source-data audit of Membrez et al., *Nature Metabolism* (2024): Fig. 3e and Extended Data Fig. 3c

**Author:** lordmaster (mithril-logic)

This repository documents an anomaly in the publisher-hosted source data of one *Nature Metabolism* paper. Every number below is computed directly from the unmodified files bundled in [`data/`](data/), and every claim is re-checked by [`scripts/reproduce.py`](scripts/reproduce.py). The observations describe the published data and figures; they do not attribute intent to any individual.

## Paper

**Membrez et al., *Nature Metabolism* (2024).** "Trigonelline is an NAD+ precursor that improves muscle function during ageing and is reduced in human sarcopenia."
Membrez M, Migliavacca E, Christen S, et al., Sorrentino V, Feige JN.
*Nature Metabolism* 6, 433-447 (2024). DOI: [10.1038/s42255-024-00997-x](https://doi.org/10.1038/s42255-024-00997-x) (PMID 38504132, PMC10963276).

## Summary

In the Source Data for **Fig. 3e** (trigonelline vs control) and **Extended Data Fig. 3c** (NR vs control), every value reported for the gene **`pdr-1`** is the value reported for **`dct-1`** in the same replicate, multiplied by one constant, about 1.1654. This holds for all 18 replicate measurements across the two figures (6 control, 6 trigonelline, 6 NR). The constant equals 1 divided by the geometric mean of the `dct-1` control values, which fits `dct-1` having been normalized to its first control replicate while `pdr-1` is the same set of measurements normalized to the control geometric mean.

As a result, the two genes give the same fold change and the same t-test p-value in both figures, and the figures do not contain an independent `pdr-1` measurement.

## What the source data show

Source Data Fig. 3 (`42255_2024_997_MOESM4_ESM.xlsx`, sheet `Figure 3`, block labelled `figure 3e`) and Source Data Extended Data Fig. 3 (`42255_2024_997_MOESM8_ESM.xlsx`, sheet `Extended data Figure 3`, block labelled `Ext figure 3c`). The relevant cells are hardcoded values, not formulas.

| Group | Replicates | pdr-1 / dct-1 ratios |
|---|---:|---|
| Control (Fig. 3e) | 6 | 1.1654070, 1.1654066, 1.1654060, 1.1654047, 1.1654068, 1.1654062 |
| Trigonelline (Fig. 3e) | 6 | 1.1653639, 1.1654474, 1.1654323, 1.1654112, 1.1653964, 1.1654190 |
| NR (Ext. Data Fig. 3c) | 6 | 1.1654063, 1.1654062, 1.1654057, 1.1654063, 1.1654055, 1.1654051 |

* The trigonelline `pdr-1` values are stored to 4 decimals, which accounts for their slightly wider spread.
* Across all 18 pairs the Pearson correlation between `dct-1` and `pdr-1` is 0.9999999976.
* The geometric mean of the six `dct-1` control values is 0.858069939, and 1 / 0.858069939 = 1.165406169. The first control replicate of `dct-1` is exactly 1, and the first control replicate of `pdr-1` is 1.165407.
* The six control values of `dct-1` are identical in the two files, and so are the six control values of `pdr-1`.

Fold change and unpaired two-sided t-test (equal variances), recomputed from the source data:

| Comparison | dct-1 fold change | dct-1 p | pdr-1 fold change | pdr-1 p |
|---|---:|---:|---:|---:|
| Fig. 3e, trigonelline vs control | 1.433835 | 0.010091 | 1.433842 | 0.010091 |
| Ext. Data Fig. 3c, NR vs control | 1.373848 | 0.001066 | 1.373848 | 0.001066 |

The workbook itself stores 0.0101 for `dct-1` and 0.01 for `pdr-1` in Fig. 3e.

![pdr-1 vs dct-1](figures/fig1_pdr1_vs_dct1.png)

## What the published figures show

The article text says trigonelline "activated the expression of genes linked to mitochondrial respiration and proteostasis (Fig. 3e), similar to NR (Extended Data Fig. 3c ...)". In the published Fig. 3e and Extended Data Fig. 3c, the `dct-1` and `pdr-1` bars carry the same significance marks, `dct-1` is the only gene whose control bar sits at ~0.87 rather than ~1.0 (normalized to replicate 1 instead of the control geometric mean), and the `pdr-1` bars and replicate dots sit at the `dct-1` values scaled by 1.1654 (for example, the top trigonelline dot is ~1.72 for `dct-1` and ~2.00 for `pdr-1`). This confirms the published figures themselves were plotted from the scaled copy.

![Published Fig. 3e and Extended Data Fig. 3c](figures/fig2_published_panels.png)

## Interpretation and possible innocent explanation

The most plausible innocent explanation is an accidental copy of one qPCR column during spreadsheet normalization, with the copy normalized differently. Whatever the cause, the deposited `pdr-1` values are not independent of `dct-1`, so the two bars do not provide two independent gene measurements.

## Novelty

As of 24 December 2026, Crossref lists no correction or retraction for this DOI. Web searches found no public report of this relationship. PubPeer could not be checked directly because its pages return a JavaScript challenge, so novelty on PubPeer is unconfirmed.

## Data files

See [`data/MANIFEST.md`](data/MANIFEST.md) for file descriptions, sizes, SHA-256 checksums and official URLs.

## Reproducing

```bash
git clone https://github.com/mithril-logic/membrez-2024-nature-metabolism-audit
cd membrez-2024-nature-metabolism-audit
pip install -r scripts/requirements.txt
python3 scripts/reproduce.py             # verifies checksums and recomputes every number above
python3 scripts/reproduce.py --figures   # also regenerates figures/fig2_published_panels.png
```

The script exits with status 0 only if all 23 checks pass, and prints `23/23 checks passed`. Only `openpyxl` is needed for the checks (`matplotlib` and `Pillow` for `--figures`).

## Repository layout

```
README.md                 this write-up
figures/                  evidence figures
scripts/reproduce.py      verification script
scripts/requirements.txt  Python dependencies
data/                     unmodified source files
data/MANIFEST.md          file list, descriptions, sizes, SHA-256, official URLs
data/SHA256SUMS           SHA-256 checksums of the bundled files
```

## Licence note

The bundled source files are unmodified copies of the publisher's and PMC's files for the article, included for criticism and review. The image in `figures/` is a plot computed from those files.
