import sys

from pytestarch import EvaluableArchitecture, Rule

CUSTOMER_MODELS = r"pytestarch-demo\.customer-service\.customer-models\..*"
ORDER_MODELS = r"pytestarch-demo\.order-service\.order-models\..*"
CUSTOMER_SERVICE = r"pytestarch-demo\.customer-service\..*"
ORDER_SERVICE = r"pytestarch-demo\.order-service\..*"

ALLOWED_MODEL_DEPS = {"pydantic", *sys.stdlib_module_names}


def allowed_for_models(arch: EvaluableArchitecture) -> list[str]:
    # pytestarch's `are_named` only accepts nodes that actually exist in the
    # graph, so expand the allow-list to whatever is currently present.
    return [m for m in arch.modules if m.split(".", 1)[0] in ALLOWED_MODEL_DEPS]


def test_customer_models_only_uses_pydantic_and_stdlib(workspace_arch):
    rule = (
        Rule()
        .modules_that()
        .have_name_matching(CUSTOMER_MODELS)
        .should_not()
        .import_modules_except_modules_that()
        .are_named(allowed_for_models(workspace_arch))
    )
    rule.assert_applies(workspace_arch)


def test_order_models_only_uses_pydantic_and_stdlib(workspace_arch):
    rule = (
        Rule()
        .modules_that()
        .have_name_matching(ORDER_MODELS)
        .should_not()
        .import_modules_except_modules_that()
        .are_named(allowed_for_models(workspace_arch))
    )
    rule.assert_applies(workspace_arch)


def test_customer_service_does_not_import_order_service(workspace_arch):
    rule = (
        Rule()
        .modules_that()
        .have_name_matching(CUSTOMER_SERVICE)
        .should_not()
        .import_modules_that()
        .are_named(["order_models"])
    )
    rule.assert_applies(workspace_arch)


def test_order_service_does_not_import_customer_service(workspace_arch):
    rule = (
        Rule()
        .modules_that()
        .have_name_matching(ORDER_SERVICE)
        .should_not()
        .import_modules_that()
        .are_named(["customer_models"])
    )
    rule.assert_applies(workspace_arch)
