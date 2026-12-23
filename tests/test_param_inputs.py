"""How the parameters of an app's functions become inputs: any parameter name, unions
written with a bar, selectors of non-text options, and app objects that are not plain
functions."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from inspect import Parameter
from typing import Any, Literal, Optional, Union, get_args

import pytest

from front.data_binding import BoundData
from front.elements import SelectorBase
from front.elements.elements import (
    DEFAULT_INPUT_KEY,
    ELEMENT_KEY,
    ExecContainerBase,
    FrontContainerBase,
    IntInputBase,
    OutputBase,
    TextInputBase,
    mk_input_element_specs,
)
from front.elements.tree_maker_base import ElementTreeMaker
from front.util import dflt_trans


class _Rendered:
    def render(self):
        return self.view_value


@dataclass
class _Text(_Rendered, TextInputBase):
    pass


@dataclass
class _Int(_Rendered, IntInputBase):
    pass


@dataclass
class _Selector(_Rendered, SelectorBase):
    pass


@dataclass
class _Out(OutputBase):
    def render(self):
        return self.output


class _Section(ExecContainerBase):
    def render(self):
        self._submit(self._render_inputs())
        return self.children[-1].output

    def _noneable(self, input):
        return input


def _section(func, **inputs):
    state = {}
    return _Section(
        obj=func,
        inputs={
            str: {ELEMENT_KEY: _Text},
            int: {ELEMENT_KEY: _Int},
            DEFAULT_INPUT_KEY: {"bound_data_factory": lambda k: BoundData(k, state)},
            **inputs,
        },
        output={ELEMENT_KEY: _Out},
        name="the section",
        tooltip="the tooltip",
    )


# -------------------------------------------------------------------- parameter names


def test_parameters_named_like_the_arguments_of_the_container():
    def func(name="n", obj="o", display="d", tooltip="t", output="out"):
        return name, obj, display, tooltip, output

    section = _section(func)

    assert (section.obj, section.name, section.tooltip) == (
        func,
        "the section",
        "the tooltip",
    )
    assert [c.name for c in section.children] == [
        "name",
        "obj",
        "display",
        "tooltip",
        "output",
        "output",  # what the function returns, after the input of that name
    ]
    assert section() == ("n", "o", "d", "t", "out")


def test_containers_still_take_child_specs_as_keyword_arguments():
    class Box(FrontContainerBase):
        def render(self):
            return [child.name for child in self.children]

    spec = {ELEMENT_KEY: _Out}
    assert Box(name="box", a=spec, b=dict(spec, name="renamed"))() == ["a", "renamed"]


# ------------------------------------------------------------------------------ unions


@pytest.mark.parametrize("annotation", [int | None, None | int, Optional[int]])
def test_optional_is_the_same_however_it_is_written(annotation):
    def func(x: annotation = 3):
        return x

    spec = mk_input_element_specs(func, {int: {"min_value": 0}})["x"]
    assert spec["min_value"] == 0 and spec["is_noneable"] is True

    section = _section(func)
    assert isinstance(section.children[0], _Int)
    assert section() == 3


@pytest.mark.parametrize("annotation", [int | str, Union[int, str], int | str | None])
def test_union_of_several_types_gets_the_input_of_any(annotation):
    def func(x: annotation = "a"):
        return x

    inputs = {int: {"min_value": 0}, Any: {"type": "text"}}
    spec = mk_input_element_specs(func, inputs)["x"]
    assert spec["type"] == "text" and "min_value" not in spec
    assert spec["is_noneable"] is (type(None) in get_args(annotation))


@pytest.mark.parametrize("annotation", [int | str, Union[int, str]])
def test_union_of_several_types_is_accepted_when_the_config_names_the_input(annotation):
    def func(x: annotation = "a"):
        return x

    section = _section(func, x={ELEMENT_KEY: _Text})
    assert isinstance(section.children[0], _Text) and section() == "a"


# --------------------------------------------------------------------------- selectors


def _rendered_selector(options, default, annotation=Parameter.empty, **state):
    selector = _Selector(
        obj=Parameter(
            "n",
            Parameter.POSITIONAL_OR_KEYWORD,
            default=default,
            annotation=annotation,
        ),
        input_key="n",
        bound_data_factory=lambda key: BoundData(key, state=state),
        options=options,
    )
    return selector(), selector._preselected_index


def _rendered_type_and_value(*args, **state):
    value, index = _rendered_selector(*args, **state)
    return type(value), value, index


def test_selector_preselects_a_default_that_is_not_text():
    assert _rendered_type_and_value([1, 2, 3], 2) == (int, 2, 1)
    assert _rendered_type_and_value([0.5, 1.5], 1.5) == (float, 1.5, 1)
    assert _rendered_type_and_value(None, 2, Literal[1, 2, 3]) == (int, 2, 1)


def test_selector_finds_a_default_among_options_given_as_text():
    assert _rendered_type_and_value(["1", "2"], 2) == (str, "2", 1)
    assert _rendered_type_and_value(["1", 1], 1) == (int, 1, 1)


def test_selector_falls_back_to_the_first_option():
    assert _rendered_type_and_value([1, 2], 7) == (int, 1, 0)
    assert _rendered_type_and_value([1, 2], None) == (int, 1, 0)
    in_state = _rendered_type_and_value(["auto", "None"], None, n_view=None)
    assert in_state == (str, "auto", 0)


# ------------------------------------------------------------------------- app objects


class _Adder:
    def __init__(self, a: int = 1, b: int = 2):
        self.total = a + b

    def add(self, c: int = 3):
        return self.total + c


@pytest.mark.parametrize("obj", [math.sqrt, _Adder, _Adder().add, len])
def test_any_callable_can_be_an_app_object(obj):
    (front_obj,) = dflt_trans([obj])
    assert front_obj == obj and front_obj.__name__ == obj.__name__

    class Root(FrontContainerBase):
        def render(self):
            return [child.obj for child in self.children]

    spec = {ELEMENT_KEY: Root, Callable: {ELEMENT_KEY: _Out}}
    assert ElementTreeMaker().mk_tree([front_obj], spec)() == [obj]


def test_a_method_of_the_parent_class_stays_that_method():
    class Child(_Adder):
        def add(self, c: int = 3):
            return "overridden"

        def parent_add(self):
            return super().add

    (front_obj,) = dflt_trans([Child().parent_add()])
    assert front_obj(1) == 4


def test_an_app_object_gets_the_spec_of_its_type():
    class Root(FrontContainerBase):
        def render(self):
            return [child.name for child in self.children]

    spec = {ELEMENT_KEY: Root, type: {ELEMENT_KEY: _Out, "name": "a class"}}
    assert ElementTreeMaker().mk_tree([_Adder], spec)() == ["a class"]
