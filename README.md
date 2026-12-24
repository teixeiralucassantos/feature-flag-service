# Feature Flag Service

Serviço de **feature flags** com **rollout percentual estável** (via
hash consistente), **regras de segmentação** (liberar para um time ou
país antes do rollout geral) e **variantes multivariadas** (teste
A/B/n) — a infraestrutura por trás de lançamentos graduais em produção,
implementada do zero.

## Problema resolvido

Um rollout percentual ingênuo (`random() < percentage`) muda o
resultado a cada avaliação para o mesmo usuário — ele "pisca" dentro e
fora da feature a cada requisição. A técnica correta é **hash
consistente**: o par (usuário, flag) sempre cai no mesmo balde de 0 a
99, então o mesmo usuário tem sempre o mesmo resultado para um dado
percentual de rollout, mas usuários diferentes (ou o mesmo usuário em
flags diferentes) se distribuem de forma independente e uniforme.

## Funcionalidades

- **Hash consistente** (`hashing.py`): mapeia (usuário, flag) para um
  balde estável de 0 a 99, verificado por distribuição estatística
  sobre milhares de amostras.
- **Regras de segmentação** (`rules.py`): `eq`, `in`, `gt`, `lt` sobre
  atributos de contexto (time, país, plano), com precedência sobre o
  rollout percentual.
- **Variantes multivariadas** (`flag.py`, `evaluator.py`): pesos que
  devem somar 100, com seleção de variante também por hash consistente
  (mesmo usuário sempre cai na mesma variante).
- **Avaliação com ordem de precedência clara** (`evaluator.py`):
  interruptor geral → regra de segmentação → rollout percentual →
  variante — cada decisão vem com uma razão explícita
  (`flag_disabled`, `targeting_rule_matched`, `in_rollout`,
  `not_in_rollout`).
- **Persistência e API REST** (`storage.py`, `api.py`): CRUD de flags
  e avaliação via HTTP.

## Arquitetura

```
src/feature_flags/
├── hashing.py       # hash consistente usuario+flag -> balde 0-99
├── rules.py            # regras de segmentacao
├── flag.py                # definicao do flag (rollout, variantes)
├── evaluator.py              # decide ligado/desligado + variante
├── storage.py                    # persistencia (SQLite)
└── api.py                           # API REST (FastAPI)
```

## Pré-requisitos

- Python 3.11+
- (opcional) Docker e Docker Compose

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

```bash
uvicorn feature_flags.api:app --app-dir src --reload --port 8008
```

## Exemplo de uso

```bash
curl -X PUT http://localhost:8008/flags/novo-checkout -H "Content-Type: application/json" -d '{
  "enabled": true,
  "rollout_percentage": 25,
  "targeting_rules": [{"attribute": "time", "operator": "eq", "value": "qa"}]
}'

curl "http://localhost:8008/flags/novo-checkout/evaluate?user_id=user-123"
```

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| PUT | `/flags/{key}` | Cria ou atualiza um flag |
| GET | `/flags/{key}/evaluate?user_id=` | Avalia o flag para um usuário |
| POST | `/flags/{key}/evaluate` | Avalia com contexto de segmentação |
| GET | `/health` | Verificação de disponibilidade |

## Testes

```bash
pytest
```

Os testes verificam: estabilidade do hash (mesmo usuário sempre no
mesmo balde), distribuição uniforme sobre 10.000 amostras, que 0% e
100% de rollout são sempre determinísticos, que uma regra de
segmentação casada sempre vence mesmo com rollout 0%, que a fração real
de usuários habilitados num rollout de 30% fica estatisticamente perto
de 30% sobre 5.000 amostras, e que a distribuição de variantes respeita
os pesos configurados dentro de uma tolerância estatística razoável.

## Limitações conhecidas

- A verificação estatística de distribuição e de rollout usa
  tolerâncias (não valores exatos), já que hash consistente é uma
  aproximação probabilística, não uma amostragem perfeita.
- Sem suporte a flags dependentes de outros flags (prerequisitos).

## Licença

MIT — ver [LICENSE](LICENSE).
