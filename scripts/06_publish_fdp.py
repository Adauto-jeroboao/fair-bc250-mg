"""Create catalog, dataset and distributions in the FAIR Data Point via its REST API and publish them.

POST /tokens -> POST /catalog, /dataset, /distribution (Turtle) -> PUT {iri}/meta/state {'current': 'PUBLISHED'}."""
import config  # noqa: F401

