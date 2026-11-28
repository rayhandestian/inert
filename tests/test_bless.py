"""`bless` writes measured verdicts back into a lab file as expect = lines."""
from inert.bless import bless_text

SRC = '''[tool]
id = "x"

[[lab]]
id = "one"
title = "t"

[[lab.run]]
id = "a"
intent = "inspect"
argv = ["true"]

[[lab.run]]
id = "b"
intent = "build"
expect = "inert"
argv = ["true"]

[[lab]]
id = "two"

[[lab.run]]
id = "a"
intent = "edit"   # same run id, different lab
sh = "true"
'''


def test_expect_is_inserted_after_intent_for_runs_that_have_none():
    out, n = bless_text(SRC, {("one", "a"): "fires", ("two", "a"): "inert"})
    assert n == 2
    assert 'id = "a"\nintent = "inspect"\nexpect = "fires"\nargv = ["true"]' in out
    assert 'intent = "edit"   # same run id, different lab\nexpect = "inert"\nsh = "true"' in out


def test_existing_expectations_are_left_alone():
    out, n = bless_text(SRC, {("one", "b"): "fires"})
    assert n == 0 and out == SRC


def test_runs_without_a_measurement_are_left_alone():
    out, n = bless_text(SRC, {})
    assert n == 0 and out == SRC
