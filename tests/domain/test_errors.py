from covered.domain.errors import describe_validation_errors

ERRORS = [
    {"loc": ("rules", 0, "params"), "msg": "Field required"},
    {"loc": (), "msg": "Value error, end before start"},
    {"loc": ("currency",), "msg": "String should match pattern"},
]


def test_describe_validation_errors_joins_location_and_message():
    assert describe_validation_errors(ERRORS) == (
        "rules.0.params: Field required; Value error, end before start; "
        "currency: String should match pattern"
    )


def test_describe_validation_errors_limit_counts_the_rest():
    assert describe_validation_errors(ERRORS, limit=1) == (
        "rules.0.params: Field required (+2 more)"
    )
    assert describe_validation_errors(ERRORS, limit=3).endswith("pattern")
