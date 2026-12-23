# About this build

This documentation was built on **2026-12-23 16:35 UTC** from commit 2ce1c37 on branch master, for **front 0.1.116** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 2ce1c37b71664a4deaf6f195943a2e2589953ff3 |
| Branch              | master                                   |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/front          |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/front                                                                  |
| Run          | 51383078974                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 2ce1c37b71664a4deaf6f195943a2e2589953ff3 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.28  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme pydata_sphinx_theme) |
| accent        | #23691d                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.1.116, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/i2mint/front && cd front
git checkout 2ce1c37b71664a4deaf6f195943a2e2589953ff3
pip install "epythet==0.2.28"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
