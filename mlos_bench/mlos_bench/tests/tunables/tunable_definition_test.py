#
# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.
#
"""Unit tests for checking tunable definition rules."""

import json5 as json
import pytest

from mlos_bench.tunables.tunable import Tunable
from mlos_bench.tunables.tunable_types import TunableValueTypeName


def test_tunable_name() -> None:
    """Check that tunable name is valid."""
    with pytest.raises(ValueError):
        # ! characters are currently disallowed in tunable names
        Tunable(name="test!tunable", config={"type": "float", "range": [0, 1], "default": 0})


def test_categorical_required_params() -> None:
    """Check that required parameters are present for categorical tunables."""
    json_config = """
    {
        "type": "categorical",
        "values_missing": ["foo", "bar", "baz"],
        "default": "foo"
    }
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


def test_categorical_weights() -> None:
    """Instantiate a categorical tunable with weights."""
    json_config = """
    {
        "type": "categorical",
        "values": ["foo", "bar", "baz"],
        "values_weights": [25, 25, 50],
        "default": "foo"
    }
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    tunable = Tunable(name="test", config=config)
    assert tunable.weights == [25, 25, 50]


def test_categorical_weights_wrong_count() -> None:
    """Try to instantiate a categorical tunable with incorrect number of weights."""
    json_config = """
    {
        "type": "categorical",
        "values": ["foo", "bar", "baz"],
        "values_weights": [50, 50],
        "default": "foo"
    }
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


def test_categorical_weights_wrong_values() -> None:
    """Try to instantiate a categorical tunable with invalid weights."""
    json_config = """
    {
        "type": "categorical",
        "values": ["foo", "bar", "baz"],
        "values_weights": [-1, 50, 50],
        "default": "foo"
    }
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


def test_categorical_wrong_params() -> None:
    """Disallow range param for categorical tunables."""
    json_config = """
    {
        "type": "categorical",
        "values": ["foo", "bar", "foo"],
        "range": [0, 1],
        "default": "foo"
    }
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


def test_categorical_disallow_special_values() -> None:
    """Disallow special values for categorical values."""
    json_config = """
    {
        "type": "categorical",
        "values": ["foo", "bar", "foo"],
        "special": ["baz"],
        "default": "foo"
    }
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


def test_categorical_tunable_disallow_repeats() -> None:
    """Disallow duplicate values in categorical tunables."""
    with pytest.raises(ValueError):
        Tunable(
            name="test",
            config={
                "type": "categorical",
                "values": ["foo", "bar", "foo"],
                "default": "foo",
            },
        )


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_tunable_disallow_null_default(tunable_type: TunableValueTypeName) -> None:
    """Disallow null values as default for numerical tunables."""
    with pytest.raises(ValueError):
        Tunable(
            name=f"test_{tunable_type}",
            config={
                "type": tunable_type,
                "range": [0, 10],
                "default": None,
            },
        )


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_tunable_disallow_out_of_range(tunable_type: TunableValueTypeName) -> None:
    """Disallow out of range values as default for numerical tunables."""
    with pytest.raises(ValueError):
        Tunable(
            name=f"test_{tunable_type}",
            config={
                "type": tunable_type,
                "range": [0, 10],
                "default": 11,
            },
        )


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_tunable_wrong_params(tunable_type: TunableValueTypeName) -> None:
    """Disallow values param for numerical tunables."""
    with pytest.raises(ValueError):
        Tunable(
            name=f"test_{tunable_type}",
            config={
                "type": tunable_type,
                "range": [0, 10],
                "values": ["foo", "bar"],
                "default": 0,
            },
        )


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_tunable_required_params(tunable_type: TunableValueTypeName) -> None:
    """Disallow null values param for numerical tunables."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range_missing": [0, 10],
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name=f"test_{tunable_type}", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_tunable_invalid_range(tunable_type: TunableValueTypeName) -> None:
    """Disallow invalid range param for numerical tunables."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 10, 7],
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(AssertionError):
        Tunable(name=f"test_{tunable_type}", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_tunable_reversed_range(tunable_type: TunableValueTypeName) -> None:
    """Disallow reverse range param for numerical tunables."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [10, 0],
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name=f"test_{tunable_type}", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_weights(tunable_type: TunableValueTypeName) -> None:
    """Instantiate a numerical tunable with weighted special values."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "special": [0],
        "special_weights": [0.1],
        "range_weight": 0.9,
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    tunable = Tunable(name="test", config=config)
    assert tunable.special == [0]
    assert tunable.weights == [0.1]
    assert tunable.range_weight == 0.9


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_quantization(tunable_type: TunableValueTypeName) -> None:
    """Instantiate a numerical tunable with quantization."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "quantization_bins": 11,
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    tunable = Tunable(name="test", config=config)
    expected = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    assert tunable.quantization_bins == len(expected)
    assert pytest.approx(list(tunable.quantized_values or []), 1e-8) == expected
    assert not tunable.is_log


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_log(tunable_type: TunableValueTypeName) -> None:
    """Instantiate a numerical tunable with log scale."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "log": true,
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    tunable = Tunable(name="test", config=config)
    assert tunable.is_log


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_weights_no_specials(tunable_type: TunableValueTypeName) -> None:
    """Raise an error if special_weights are specified but no special values."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "special_weights": [0.1, 0.9],
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_weights_non_normalized(tunable_type: TunableValueTypeName) -> None:
    """Instantiate a numerical tunable with non-normalized weights of the special
    values.
    """
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "special": [-1, 0],
        "special_weights": [0, 10],
        "range_weight": 90,
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    tunable = Tunable(name="test", config=config)
    assert tunable.special == [-1, 0]
    assert tunable.weights == [0, 10]  # Zero weights are ok
    assert tunable.range_weight == 90


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_weights_wrong_count(tunable_type: TunableValueTypeName) -> None:
    """Try to instantiate a numerical tunable with incorrect number of weights."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "special": [0],
        "special_weights": [0.1, 0.1, 0.8],
        "range_weight": 0.1,
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_weights_no_range_weight(tunable_type: TunableValueTypeName) -> None:
    """Try to instantiate a numerical tunable with weights but no range_weight."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "special": [0, -1],
        "special_weights": [0.1, 0.2],
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_range_weight_no_weights(tunable_type: TunableValueTypeName) -> None:
    """Try to instantiate a numerical tunable with specials but no range_weight."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "special": [0, -1],
        "range_weight": 0.3,
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_range_weight_no_specials(tunable_type: TunableValueTypeName) -> None:
    """Try to instantiate a numerical tunable with specials but no range_weight."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "range_weight": 0.3,
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_weights_wrong_values(tunable_type: TunableValueTypeName) -> None:
    """Try to instantiate a numerical tunable with incorrect number of weights."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "special": [0],
        "special_weights": [-1],
        "range_weight": 10,
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_numerical_quantization_wrong(tunable_type: TunableValueTypeName) -> None:
    """Instantiate a numerical tunable with invalid number of quantization points."""
    json_config = f"""
    {{
        "type": "{tunable_type}",
        "range": [0, 100],
        "quantization_bins": 0,
        "default": 0
    }}
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test", config=config)


def test_bad_type() -> None:
    """Disallow bad types."""
    json_config = """
    {
        "type": "foo",
        "range": [0, 10],
        "default": 0
    }
    """
    config = json.loads(json_config)
    assert isinstance(config, dict)
    with pytest.raises(ValueError):
        Tunable(name="test_bad_type", config=config)


@pytest.mark.parametrize("tunable_type", ["int", "float"])
def test_quantized_range_validation(tunable_type: TunableValueTypeName) -> None:
    """Opt into quantization checking while preserving regular and special values."""
    tunable = Tunable(
        name="test",
        config={
            "type": tunable_type,
            "range": [2, 10],
            "quantization_bins": 5,
            "special": [-1, 3],
            "default": 2,
        },
    )
    for value in [2, 4, 6, 8, 10]:
        assert tunable.in_range(value, check_quantization=True)
        assert tunable.is_valid(value, check_quantization=True)

    # Inside the numerical range, but not in any quantization bin.
    assert tunable.in_range(5)
    assert tunable.is_valid(5)
    assert not tunable.in_range(5, check_quantization=True)
    assert not tunable.is_valid(5, check_quantization=True)

    # Special values can lie inside or outside the regular range.
    for value in [-1, 3]:
        assert not tunable.in_range(value, check_quantization=True)
        assert tunable.is_valid(value, check_quantization=True)
    assert not tunable.is_valid(11, check_quantization=True)


def test_quantized_float_rounding() -> None:
    """Accept harmless floating-point rounding without accepting off-grid values."""
    tunable = Tunable(
        name="test",
        config={"type": "float", "range": [0, 1], "quantization_bins": 11, "default": 0},
    )
    assert tunable.in_range(0.3, check_quantization=True)
    assert tunable.in_range(0.1 + 0.2, check_quantization=True)
    assert not tunable.in_range(0.31, check_quantization=True)


def test_quantized_integer_nondivisible_range() -> None:
    """Validate against the existing integer bin generation semantics."""
    tunable = Tunable(
        name="test",
        config={"type": "int", "range": [1, 12], "quantization_bins": 4, "default": 1},
    )
    assert list(tunable.quantized_values or []) == [1, 4, 7, 10]
    assert tunable.in_range(10, check_quantization=True)
    assert not tunable.in_range(12, check_quantization=True)
    assert not tunable.in_range(4.5, check_quantization=True)


def test_quantization_check_unquantized(
    tunable_float: Tunable, tunable_categorical: Tunable
) -> None:
    """The optional flag does not change unquantized or categorical validation."""
    assert tunable_float.in_range(0.31, check_quantization=True)
    assert tunable_float.is_valid(0.31, check_quantization=True)
    assert tunable_categorical.is_valid("Standard_B4ms", check_quantization=True)
    assert not tunable_categorical.in_range("Standard_B4ms", check_quantization=True)


def test_quantized_integer_more_bins_than_values() -> None:
    """Over-specified bins cannot make valid integer values uncheckable."""
    tunable = Tunable(
        name="test",
        config={"type": "int", "range": [0, 1], "quantization_bins": 3, "default": 0},
    )
    assert list(tunable.quantized_values or []) == [0, 1]
    assert tunable.in_range(0, check_quantization=True)
    assert tunable.is_valid(1, check_quantization=True)
    assert not tunable.in_range(0.5, check_quantization=True)


def test_quantized_float_large_offset_rounding() -> None:
    """Allow representable floating point rounding at a large range offset."""
    start = 1e9
    tunable = Tunable(
        name="test",
        config={
            "type": "float",
            "range": [start, start + 1],
            "quantization_bins": 11,
            "default": start,
        },
    )
    assert tunable.in_range((start + 0.1) + 0.2, check_quantization=True)
    assert tunable.is_valid((start + 0.1) + 0.2, check_quantization=True)
    assert not tunable.in_range(start + 0.35, check_quantization=True)
