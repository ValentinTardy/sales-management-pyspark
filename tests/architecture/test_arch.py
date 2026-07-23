from pytest_archon import archrule


def test_api_isolation():
    (archrule("API isolation").match("src.api").should_not_import("tests").check("src"))


def test_core_independence():
    (
        archrule("Core independence")
        .match("src.core")
        .should_not_import("src.api")
        .check("src")
    )
