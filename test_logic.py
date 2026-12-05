from modules.forward_chaining import run_forward_chaining
from modules.certainty_factor import calculate_rule_cf

RULES = [
    {"code":"R07","diagnosis_code":"K04","diagnosis_name":"Pendingin",
     "expert_cf":0.90,"conditions":["G07","G08"]},
    {"code":"R08","diagnosis_code":"K04","diagnosis_name":"Pendingin",
     "expert_cf":0.65,"conditions":["G08"]},
]

def test_specific_rule_preferred():
    found = run_forward_chaining({"G07":0.8,"G08":1.0}, RULES)
    assert len(found) == 1
    assert found[0]["code"] == "R07"
    assert abs(calculate_rule_cf(found[0], {"G07":0.8,"G08":1.0}) - 0.72) < 1e-9

def test_single_symptom_rule():
    found = run_forward_chaining({"G08":0.6}, RULES)
    assert len(found) == 1
    assert found[0]["code"] == "R08"

def test_no_matching_rule():
    found = run_forward_chaining({"G01":1.0}, RULES)
    assert found == []
