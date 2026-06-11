import json
import os

# --- FILTER 1: RULE-BASED CAREER STAGE ---
def filter_by_career_stage(supervisors):
    """Removes candidates who are clearly not Principal Investigators."""
    blocked_titles = ["Postdoctoral Researcher", "PhD Candidate", "Research Assistant", "Postdoc", "Graduate Student"]
    valid = []
    rejected = []

    for sup in supervisors:
        if sup.get("current_title") in blocked_titles:
            rejected.append((sup, "Failed Career Stage Check: Title too junior"))
        else:
            valid.append(sup)
            
    return valid, rejected

# --- FILTER 2: SEMANTIC DOMAIN LEAKAGE ---
def mock_llm_domain_classifier(evidence_text):
    """
    Mocks an LLM call. In production, this sends the prompt to OpenAI/Gemini 
    to classify the abstract into a strict taxonomy.
    """
    text = evidence_text.lower()
    # Simulating the LLM's semantic understanding
    if "roman" in text or "ancient" in text or "history" in text:
        return "Humanities"
    elif "psychology" in text or "trauma" in text and "roman" not in text:
        return "Clinical Psychology"
    elif "plastic" in text or "materials" in text:
        return "Materials Science"
    else:
        return "STEM"

def filter_by_domain_relevance(supervisors, target_domain):
    """
    Prevents keyword leakage by explicitly classifying the supervisor's 
    evidence (papers/grants) and ensuring it matches the student's domain.
    """
    valid = []
    rejected = []

    for sup in supervisors:
        # Combine all evidence titles to feed to our "LLM"
        evidence_dump = " ".join([p["title"] for p in sup["evidence"]["papers"]] + 
                                 [g["title"] for g in sup["evidence"]["grants"]])
        
        # PROMPT STRATEGY: Classify the actual discipline of this text
        classified_domain = mock_llm_domain_classifier(evidence_dump)
        
        # If the classified domain of the grant completely mismatches the student's target...
        if classified_domain == "Humanities" and target_domain != "Humanities":
            rejected.append((sup, f"Failed Domain Check: Misleading keywords. Actually belongs to {classified_domain}."))
        else:
            valid.append(sup)
            
    return valid, rejected

# --- PIPELINE EXECUTION ---
def run_pipeline():
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic_supervisors.json")
    with open(data_path, "r") as f:
        raw_data = json.load(f)
        
    print(f"--- INITIAL DATA ---")
    print(f"Loaded {len(raw_data)} total profiles.\n")
    
    # 1. Run the Career Stage Filter
    stage_1_passed, stage_1_rejected = filter_by_career_stage(raw_data)
    
    # 2. Run the Domain Relevance Filter (Assuming our student wants STEM/Clinical, NOT Humanities)
    dummy_student_domain = "Clinical Psychology"
    stage_2_passed, stage_2_rejected = filter_by_domain_relevance(stage_1_passed, dummy_student_domain)
    
    print(f"--- FILTER RESULTS ---")
    print(f"Passed All Filters: {len(stage_2_passed)}")
    print(f"Rejected at Career Stage: {len(stage_1_rejected)}")
    print(f"Rejected at Domain Check: {len(stage_2_rejected)}\n")
    
    print(f"--- REJECTION LOG ---")
    for rejected_profile, reason in stage_1_rejected + stage_2_rejected:
        print(f"Removed {rejected_profile['name']} -> {reason}")

if __name__ == "__main__":
    run_pipeline()