# pytestarch-demo

A small uv workspace used as a reference for a blog post about enforcing
architectural rules in Python with [PyTestArch](https://github.com/zyskarch/pytestarch).

## What's in here

Two mock services and a shared library, laid out as a uv workspace:

```
shared-libs/
  custom-core/              # utility code any service may use
customer-service/
  customer-models/          # pydantic models
  get-customer/             # AWS Lambda handler
order-service/
  order-models/             # pydantic models
  create-order/             # AWS Lambda handler
```

The code itself is intentionally trivial — the interesting part is
[`tests/test_architecture.py`](tests/test_architecture.py).

## Architectural rules

Three rules are enforced as regular pytest tests:

1. **`*-models` packages may only depend on the Python standard library and
   `pydantic`.** Expressed as a whitelist: models must not import anything
   *except* pydantic and stdlib. The allow-list is built from
   `sys.stdlib_module_names` and intersected with the nodes actually present
   in the dependency graph (pytestarch's `are_named` requires targets to exist
   as nodes).
2. **`customer-service` must not import `order-service` code.**
3. **`order-service` must not import `customer-service` code.**

Shared libraries (`custom-core`) and external dependencies
(`aws_lambda_powertools`, `pydantic`, …) are allowed from either service.

## Running the tests

```sh
uv sync
uv run pytest tests/ -v
```

## Demonstrating violations

The repository is checked in with the violation imports already **uncommented**,
so out of the box the architecture tests fail — that's the point of the demo.
Comment the marked lines back out to see the tests pass.

Each source file that participates in a rule contains an import marked with
`# uncomment to break …`. The table below lists each one and the test it
breaks:

| File | Uncommented import | Failing test |
| --- | --- | --- |
| [`customer-models/src/customer_models/customer.py`](customer-service/customer-models/src/customer_models/customer.py) | `from custom_core import date_util` | `test_customer_models_only_uses_pydantic_and_stdlib` |
| [`order-models/src/order_models/order.py`](order-service/order-models/src/order_models/order.py) | `from aws_lambda_powertools import Logger` | `test_order_models_only_uses_pydantic_and_stdlib` |
| [`get-customer/src/get_customer/lambda_function.py`](customer-service/get-customer/src/get_customer/lambda_function.py) | `from order_models.order import Order` | `test_customer_service_does_not_import_order_service` |
| [`create-order/src/create_order/lambda_function.py`](order-service/create-order/src/create_order/lambda_function.py) | `from customer_models.customer import Customer` | `test_order_service_does_not_import_customer_service` |

## Notes on the pytestarch setup

* A single evaluable architecture ([`tests/conftest.py`](tests/conftest.py))
  covers the whole workspace. `exclude_external_libraries=False` keeps
  cross-package imports visible in the graph — pytestarch treats anything
  whose import name doesn't match a scanned file path as external, which
  includes `pydantic`, `aws_lambda_powertools`, and (because of the `src/`
  layout + dashes in folder names) also the internal packages
  `custom_core`, `customer_models`, `order_models`.
* Rule **subjects** are matched with `have_name_matching` against the
  path-derived internal module names (e.g.
  `pytestarch-demo.order-service.order-models.src.order_models.order`).
* Rule **objects** are matched with `are_named` against the original dotted
  import paths (e.g. `order_models`, `customer_models`, `pydantic`).
