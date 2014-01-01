# Synthetic GitHub Contribution Calendar test

The entire history of this repository is synthetic. Simulated author and
committer timestamps cover 2014-01-01 through 2026-12-29 UTC, including
dates before account registration. These records are test data only.
They do not document development, employment or account age.

The baseline is 1,782 synthetic samples in 2026. The extension adds fixtures
for 2014–2025 and 1,515 further samples in 2026. GitHub independently assigns
calendar shades and may combine these with unrelated activity.

## Reproducing the test

Run `python3 extend.py --dry-run` from a full checkout to see the plan.
The original `generate.py` is only for the 2026 baseline.
For local tests use an isolated bare clone at the exact baseline revision
listed in extend.py. Run `python3 /path/to/extend.py --pilot` there for
five samples or `--build` on a fresh baseline clone for the entire plan.
Neither command uploads anything. Trying again on a populated branch stops.
