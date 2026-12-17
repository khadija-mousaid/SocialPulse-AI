
from human_review import (
    get_review_items,
    save_decision
)

# Display recommendations
items = get_review_items()

print("Number of recommendations:", len(items))

for item in items:
    print(
        item["recommendation_id"],
        item["title"],
        item["human_review"]["decision"]
    )


# Test one human decision
save_decision(
    recommendation_id="REC001",
    decision="approved",
    review_comment="This recommendation is relevant."
)

print("\nDecision saved successfully!")

# Verify the saved decision
items = get_review_items()

for item in items:
    if item["recommendation_id"] == "REC001":
        print(item["human_review"])
