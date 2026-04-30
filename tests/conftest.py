import pytest

from coffeecode_optimizer import Optimizer


@pytest.fixture
def op() -> Optimizer:
    return Optimizer()


@pytest.fixture
def populated() -> Optimizer:
    return Optimizer().optimize(
        title="Optimizer Happy",
        description="Compact tag creator",
        url="https://example.com/page/",
        image="https://example.com/img.jpg",
    )
