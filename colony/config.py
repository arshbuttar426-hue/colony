GATE_CONFIG = {
    "scope": {
        "core_max": 50,
        "api_max": 85,
        "test_max": 130,
        "warn_multiple": 1.5,
        "fail_multiple": 2.0,
    },
    "clarity": {
        "core_complexity_max": 4,
        "api_complexity_max": 7,
        "inheritance_max": 2,
    },
    "completeness": {
        "min_aspects": 3,
        "warn_aspects": 2,
        "fail_aspects": 2,
    },
    "validation": {
        "irr_threshold": 0.7,
        "irr_warn": 0.5,
    },
}
