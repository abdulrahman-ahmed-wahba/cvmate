from cvmate.answer_check import check_numbers

EXCERPTS = ["Project: Churn. Test accuracy 84% versus 73% for the baseline."]

good = "My model reached 84% accuracy, and the baseline had 73%."
bad = "My model reached 95% accuracy after 3 years of work."

assert check_numbers(good, EXCERPTS) == []
assert check_numbers(bad, EXCERPTS) == ["3", "95"]

print("Answer check tests passed.")
