import csv
import json
import os

# --- THE REWARD SIGNAL MATRIX ---
# Positive Signals
# ADMIT: Ultimate goal (+10)
# INTERVIEW: Extremely strong signal of match quality (+8)
# POSITIVE_REPLY: Good engagement, PI is open (+5)

# Neutral / Data Errors
# OUT_OF_OFFICE: No signal on match quality (0)
# BOUNCE: Bad email data, slight penalty to system health (-1)

# Negative Signals
# NO_REPLY: Ghosting, slight penalty to prevent recommending inactive PIs (-2)
# NOT_RECRUITING: Bad timing, PI has no funding/space right now (-3)
# WRONG_PERSON: Domain leakage, fundamental matching failure (-5)
# REJECT: PI reviewed but declined, poor match quality (-5)

REWARD_FUNCTION = {
    "ADMIT": 10.0,
    "INTERVIEW": 8.0,
    "POSITIVE_REPLY": 5.0,
    "OUT_OF_OFFICE": 0.0,
    "BOUNCE": -1.0,
    "NO_REPLY": -2.0,
    "NOT_RECRUITING": -3.0,
    "WRONG_PERSON": -5.0,
    "REJECT": -5.0
}

def ingest_outcomes_and_train():
    # UPDATED: Now pointing to student_feedbacks.csv
    csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "student_feedbacks.csv")
    
    pi_weights = {}
    institution_weights = {}
    
    print("Ingesting comprehensive historical outcome data...")
    
    # Check if the file exists before trying to open it
    if not os.path.exists(csv_path):
        print(f"Error: Could not find {csv_path}. Make sure the file is in the 'data' folder.")
        return

    with open(csv_path, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            supervisor = row["supervisor_id"]
            institution = row["institution"]
            outcome = row["outcome"].upper().strip()
            
            # Fetch reward, default to 0 if an unknown string appears
            reward = REWARD_FUNCTION.get(outcome, 0.0)
            
            # Update Scores
            pi_weights[supervisor] = pi_weights.get(supervisor, 0.0) + reward
            institution_weights[institution] = institution_weights.get(institution, 0.0) + reward

    learned_model = {
        "supervisor_scores": pi_weights,
        "institution_scores": institution_weights
    }
    
    output_path = os.path.join(os.path.dirname(__file__), "..", "data", "model_weights.json")
    with open(output_path, "w") as f:
        json.dump(learned_model, f, indent=4)
        
    print(f"Training complete. Weights updated and saved to {output_path}")
    print("Top performing PI ID:", max(pi_weights, key=pi_weights.get) if pi_weights else "None")

if __name__ == "__main__":
    ingest_outcomes_and_train()