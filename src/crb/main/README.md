# main — Main module

Joins all the other modules, following the architecture agreed in class:

```
cli.py (argparse) --RunnerInterface--> Orchestrator ("Run") --> Facade --FileStore-------> crb.fs
crb.api (web)    --RunnerInterface-->                                 --SchemaValidator--> crb.schema
                                                                      --AgreementScorer--> crb.agreement
                                                                      --...--------------> future modules
```

Each layer only knows the layer on its right, and always through an interface
(`typing.Protocol`, in `interfaces.py`). The code of `fs`, `schema` and `agreement` is not
changed: the Facade reaches it through one small adapter per module.

## Files

| File | What it does | Task | Owner |
|---|---|---|---|
| `cli.py` | Command line `crb`, built with `argparse`: `main(argv, runner=None) -> int`. Prints where each result was saved. | T1 | Garazi |
| `interfaces.py` | The interfaces between the layers (`RunnerInterface`, `FileStore`, `SchemaValidator`, `AgreementScorer`) and the results they pass (`CheckResult`, `AgreementResult`, `FileRun`, `RunResult`). | T1 | Garazi |
| `orchestrator.py` | Class `Orchestrator` (the Runner): the order of the steps and the rules of the workflow. Only talks to the Facade. `CRBError` = an error the user can fix. | T1 | Garazi |
| `facade.py` | Class `Facade`: the single door to the modules, plus `FSAdapter`, `SchemaAdapter` and `AgreementAdapter`. | T1 | Garazi |

## Commands

```bash
crb submit FILE            # store a read-only copy, print its resource id
crb check ID               # Schema checks S1-S5, write report.json
crb agree ID_A ID_B        # agreement between two stored files, write agreement.json (in A)
crb package ID             # ZIP of the resource folder (run check first)
crb run FILE [FILE_B]      # submit + check (+ agree, if both files are valid) + package
```

Results go to `./workspace` in the folder where `crb` is run. Exit codes: `0` OK, `1` a file has
format issues, `2` usage or input error (unknown id, file that cannot be opened).

## Order of the steps (`run`)

1. `can_open` every file, then `store` it → resource id (nothing is stored if one file cannot be opened)
2. Schema checks on the stored copy and `report.json` (written also when there are issues)
3. With two files, and only if both are valid: agreement → `agreement.json` in the folder of file A
4. `bundle` each resource → ZIP

## Adding a module (the "..." box)

1. Add its interface to `interfaces.py`.
2. Write an adapter in `facade.py` and give it to the `Facade` in `__init__`.
3. Add the Facade method(s) the Orchestrator needs, then the step in the Orchestrator.

Tests: `test_facade.py`, `test_orchestrator.py`, `test_cli.py`.
