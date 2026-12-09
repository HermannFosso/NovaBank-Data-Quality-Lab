# NovaBank Data Quality Lab

A credit data quality portfolio focused on trustworthy indicators, reconciliation and reproducible QA. The public candidate includes a small synthetic experiment for history coverage and installment grain, plus standalone tests.

- [Documentation française](README.md)
- [Architecture and delivery scope](docs/architecture.md)
- [Reproduction commands](docs/reproduction.md)
- [Known limits and roadmap](docs/limites.md)

```sh
python -B qa/experience_dq04.py
python -B qa/dq06/experience.py
```

The complete Home Credit runs depend on lawful data access, pinned historical references and private execution environments. The repository candidate contains synthetic data only.
