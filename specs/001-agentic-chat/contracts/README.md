# Contracts

The canonical HTTP contract is [`../../openapi.yaml`](../../openapi.yaml).

It is kept next to `product.md` and `agent.md` because later features extend
the same API. This feature does not carry a second copy.

`tests/contract/test_openapi_contract.py` loads that file and checks that the
running FastAPI schema contains each path, method, and documented status, and
that `POST /chat` advertises `text/event-stream`.
