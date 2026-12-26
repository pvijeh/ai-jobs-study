# AI Jobs Data

Public labor-market datasets and verification scripts behind the write-up on [petervijeh.com/projects/ai-job-apocalypse](https://www.petervijeh.com/projects/ai-job-apocalypse).

## Datasets included (`data/`)

1. **Indeed Hiring Lab Job Postings Tracker** (private data, CC BY 4.0, through Dec 4, 2026)
   - `data/indeed_aggregate_us.csv` — daily US seasonally adjusted job postings index (Feb 1, 2020 = 100)
   - `data/indeed_sectors_us.csv` — daily US postings across 47 occupational sectors
   - Source: https://github.com/hiring-lab/job_postings_tracker

2. **Revelio Public Labor Statistics (RPLS)** (private data from 100M+ US worker profiles, CC BY 4.0, through Nov 2026)
   - `data/revelio/` — national, NAICS sector, and SOC 2-digit occupation monthly CSVs for employment, active postings, hiring/attrition rates, posted salaries, and WARN Act mass-layoff notices
   - Source: https://github.com/revelio-labs/revelio-public-labor-statistics

3. **Anthropic Economic Index — Observed Job Exposure** (Dec 2026 release)
   - `data/anthropic_job_exposure_2026_12.csv` — real-world Claude task exposure mapped to SOC occupation codes
   - Source: https://huggingface.co/datasets/Anthropic/EconomicIndex

4. **Federal Reserve Bank of New York — Labor Market for Recent College Graduates** (government survey, Census/BLS CPS, through Sept 2026)
   - `data/nyfed_unemployment.csv` — monthly unemployment rates for recent college graduates, all workers, and all college graduates since 1990
   - Source: https://www.newyorkfed.org/research/college-labor-market

5. **AI Layoffs Register** (through Dec 15, 2026)
   - `data/ai_layoffs_register.csv` — source-cited ledger of AI-linked workforce reductions, separating explicit employer AI attribution from mixed restructurings and third-party blame
   - Source: https://ailayoffs.org/api/register.csv (archive: https://huggingface.co/datasets/ailayoffs/ai-layoffs-register)

## Reproduce

```bash
python3 scripts/analyze.py
```

To refresh the raw CSVs from upstream sources:

```bash
python3 scripts/fetch_data.py
python3 scripts/analyze.py
```

Outputs are written to `output/summary.json`, `output/indeed_sectors_summary.csv`, and `output/revelio_anthropic_soc2d.csv`.
