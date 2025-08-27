## Ejecución rápida de tests

Prerrequisito: tener la API levantada en `http://localhost:8000`.

```bash
python main.py
```

### Suites de tests (runner unificado)

- Anticipada voluntaria:
```bash
python tests/test_runner.py --suite anticipada_voluntaria
```

- Anticipada involuntaria:
```bash
python tests/test_runner.py --suite anticipada_involuntaria
```

- Ambas suites:
```bash
python tests/test_runner.py --suite todas
```

### Ejecutar desde JSON (opcionales)

- Voluntaria (JSON por defecto):
```bash
python tests/test_runner.py --suite anticipada_voluntaria --json
```

- Involuntaria (JSON por defecto):
```bash
python tests/test_runner.py --suite anticipada_involuntaria --json
```

### Test simple (1 caso)

1) Edita `tests/test_simple_case.json` con la entrada que quieras.
2) Ejecuta:
```bash
python tests/test_simple.py --case tests/test_simple_case.json
```


