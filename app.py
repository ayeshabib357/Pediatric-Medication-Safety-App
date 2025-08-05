import streamlit as st
import pandas as pd

# Load the databases
df = pd.read_csv("drug_interactions.csv")
age_df = pd.read_csv("drug_age_contraindications.csv")

# Functions
def check_interactions(prescriptions):
    risks = []
    for i in range(len(prescriptions)):
        for j in range(i+1, len(prescriptions)):
            pair = df[((df['drug1'] == prescriptions[i]) & (df['drug2'] == prescriptions[j])) |
                      ((df['drug1'] == prescriptions[j]) & (df['drug2'] == prescriptions[i]))]
            if not pair.empty:
                risks.append({
                    'drug1': prescriptions[i],
                    'drug2': prescriptions[j],
                    'severity': pair.iloc[0]['severity'],
                    'description': pair.iloc[0]['description'],
                    'reference': pair.iloc[0]['reference']
                })
    return risks

def check_age_appropriateness(prescriptions, age):
    risks = []
    for drug in prescriptions:
        row = age_df[age_df['drug'].str.lower() == drug.lower()]  # case-insensitive match
        if not row.empty:
            # Warn if age is WITHIN the contraindicated range
            if row.iloc[0]['age_min'] <= age <= row.iloc[0]['age_max']:
                risks.append({
                    'drug': drug,
                    'warning': row.iloc[0]['contraindication'],
                    'reference': row.iloc[0]['reference']
                })
    return risks


# --- Streamlit UI ---
st.title("Pediatric Medication Safety Checker")
st.write("Check for drug interactions & age-appropriateness in pediatric patients.")

# Input form
age = st.number_input("Patient Age (years):", min_value=0, max_value=18, value=5)
prescriptions = st.text_area("Enter drugs (comma separated):").split(",")

if st.button("Analyze"):
    prescriptions = [d.strip() for d in prescriptions if d.strip()]
    interaction_results = check_interactions(prescriptions)
    age_results = check_age_appropriateness(prescriptions, age)
    
    if not interaction_results and not age_results:
        st.success("No risks found. Prescription appears safe.")
    else:
        if interaction_results:
            st.subheader("Drug Interactions Found:")
            for r in interaction_results:
                st.error(f"{r['drug1']} + {r['drug2']} ({r['severity']}): {r['description']}")
                st.caption(f"Reference: {r['reference']}")
        if age_results:
            st.subheader("Age-related Warnings:")
            for r in age_results:
                st.warning(f"{r['drug']}: {r['warning']}")
                st.caption(f"Reference: {r['reference']}")
