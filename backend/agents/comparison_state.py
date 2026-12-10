
from typing_extensions import TypedDict


class ComparisonState(TypedDict, total=False):

    policy_a_name: str
    policy_b_name: str

    policy_a_text: str
    policy_b_text: str

    comparison_matrix: dict
    similarities: list
    differences: list
    policy_gaps: list
    comparative_strengths: dict
    overall_assessment: str

    comparison_timestamp: str
    errors: list
