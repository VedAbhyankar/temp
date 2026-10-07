"""Each test's outcome, kept on its item as item.rep_setup, rep_call and rep_teardown, so a
fixture can see after its test whether the test failed (tests/test_lessons.py closes and
rebuilds its shared window then)."""

import pytest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    setattr(item, "rep_" + report.when, report)
    return report
