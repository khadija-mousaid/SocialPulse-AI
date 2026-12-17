
import json
import streamlit as st
from pathlib import Path
from datetime import datetime, timezone

# Page configuration
st.set_page_config(
    page_title="SocialPulse AI",
    page_icon="📊",
    layout="wide"
)

# Project paths
BASE_DIR = Path(__file__).resolve().parent
AGENT_PATH = BASE_DIR / "data" / "agent_response.json"
DECISIONS_PATH = BASE_DIR / "data" / "human_decisions.json"


# Load agent results
with open(AGENT_PATH, "r", encoding="utf-8") as file:
    agent_data = json.load(file)


# Load human decisions
if DECISIONS_PATH.exists():
    with open(DECISIONS_PATH, "r", encoding="utf-8") as file:
        human_decisions = json.load(file)
else:
    human_decisions = {}


# Save human decisions
def save_decision(recommendation_id, decision, comment, edited_action):

    human_decisions[recommendation_id] = {
        "decision": decision,
        "review_comment": comment,
        "edited_action": edited_action if decision == "edited" else None,
        "reviewed_at": datetime.now(timezone.utc).isoformat()
    }

    with open(DECISIONS_PATH, "w", encoding="utf-8") as file:
        json.dump(
            human_decisions,
            file,
            ensure_ascii=False,
            indent=4
        )


# Dashboard header
st.title("📊 SocialPulse AI")
st.subheader("Customer Feedback Intelligence")

st.markdown("---")


# Executive Summary
st.header("Executive Summary")
st.write(agent_data["executive_summary"])



# Key Insights
st.markdown("---")
st.header("Key Customer Insights")

for insight in agent_data["key_insights"]:

    with st.expander(
        f"{insight['title']} | {insight['confidence'].upper()} confidence"
    ):
        st.write("**Observation:**")
        st.write(insight["observation"])

        st.write("**Interpretation:**")
        st.write(insight["interpretation"])

        st.write("**Business Impact:**")
        st.write(insight["business_impact"])

        st.write("**Supporting Evidence:**")

        for evidence in insight["evidence"]:
            st.info(
                f"{evidence['comment_id']}: {evidence['comment_text']}"
            )



# Business Opportunities
st.markdown("---")
st.header("Potential Business Opportunities")

for opportunity in agent_data["opportunities"]:

    with st.expander(opportunity["title"]):

        st.write(opportunity["description"])

        st.write("**Supporting Evidence:**")

        for comment_id in opportunity["supporting_evidence"]:
            st.write(f"- {comment_id}")




# Data Limitations
st.markdown("---")
st.header("Data Limitations")

for limitation in agent_data["data_limitations"]:
    st.warning(limitation)



# Recommendations
recommendations = agent_data["recommendations"]

st.header("AI-Generated Recommendations")


# Calculate decision statistics
total = len(recommendations)

approved = sum(
    1 for rec in recommendations
    if human_decisions.get(rec["recommendation_id"], {}).get("decision") == "approved"
)

rejected = sum(
    1 for rec in recommendations
    if human_decisions.get(rec["recommendation_id"], {}).get("decision") == "rejected"
)

edited = sum(
    1 for rec in recommendations
    if human_decisions.get(rec["recommendation_id"], {}).get("decision") == "edited"
)

pending = total - approved - rejected - edited


# Display metrics
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total", total)
col2.metric("Approved", approved)
col3.metric("Rejected", rejected)
col4.metric("Edited", edited)
col5.metric("Pending", pending)

st.markdown("---")


# Human Review Section
st.header("Human Review Center")

st.info(
    "Review each AI-generated recommendation. "
    "Your decisions are saved locally and no commercial action "
    "will be executed automatically."
)


# Display each recommendation
for rec in recommendations:

    recommendation_id = rec["recommendation_id"]

    current_review = human_decisions.get(
        recommendation_id, {}
    )

    current_decision = current_review.get("decision", "pending")

    with st.expander(
        f"{recommendation_id} - {rec['title']}"
    ):

        st.write("**Proposed Action:**")
        st.write(rec["action"])

        st.write("**Reason:**")
        st.write(rec["reason"])

        st.write("**Priority:**", rec["priority"].upper())

        st.write("**Expected Benefit:**")
        st.write(rec["expected_benefit"])

        st.markdown("---")

        # Display previous human review
        if current_review:
            st.subheader("Previous Human Review")

            st.write(
                "**Decision:**",
                current_review["decision"].upper()
            )

            if current_review.get("review_comment"):
                st.write(
                    "**Review Comment:**",
                    current_review["review_comment"]
                )

            if current_review.get("edited_action"):
                st.write("**Founder Modified Action:**")
                st.info(current_review["edited_action"])


        st.subheader("Founder Decision")

        with st.form(key=f"review_form_{recommendation_id}"):

            decision = st.selectbox(
                "Select your decision",
                options=["pending", "approved", "rejected", "edited"],
                index=["pending", "approved", "rejected", "edited"].index(
                    current_decision
                ),
                key=f"decision_{recommendation_id}"
            )

            review_comment = st.text_area(
                "Review comment",
                value=current_review.get("review_comment", ""),
                key=f"comment_{recommendation_id}"
            )

            edited_action = st.text_area(
                "Modified action (required only if decision is Edited)",
                value=current_review.get("edited_action") or rec["action"],
                key=f"action_{recommendation_id}"
            )

            submitted = st.form_submit_button("Save Decision")

            if submitted:

                if decision == "edited" and not edited_action.strip():
                    st.error("Please provide the modified action.")

                else:
                    save_decision(
                        recommendation_id,
                        decision,
                        review_comment,
                        edited_action.strip()
                    )

                    st.success("Decision saved successfully!")
                    st.rerun()
