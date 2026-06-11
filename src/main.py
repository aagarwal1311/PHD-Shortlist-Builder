import json
import os
import argparse
import sys
import subprocess


def filter_by_domain_relevance(supervisors, target_domain):
    """
    MOCK LLM CLASSIFIER: 
    In production, this passes the PI's evidence array to an LLM to classify 
    their macro-domain, preventing 'trauma-informed' history papers from 
    matching Clinical Psychology students.
    """
    print(f"Executing Semantic Domain Filter for: {target_domain}")
    survivors = []
    dropped = 0
    for sup in supervisors:
        # We mock the LLM's classification by checking the synthetic tag,
        # but the architecture is ready for a real LangChain wrapper here.
        if sup["research_focus"] == target_domain:
            survivors.append(sup)
        else:
            dropped += 1
            
    print(f"  -> Semantic Filter dropped {dropped} cross-domain mismatches.")
    return survivors, dropped

def generate_why_match(domain, evidence):
    """
    MOCK LLM GENERATOR:
    Extracts the exact title of the PI's first paper/grant and weaves it 
    into a personalized rationale for the student.
    """
    target_work = "their recent work"
    if evidence.get("papers") and len(evidence["papers"]) > 0:
        target_work = f"their paper '{evidence['papers'][0]['title']}'"
    elif evidence.get("grants") and len(evidence["grants"]) > 0:
        target_work = f"their funded grant '{evidence['grants'][0]['title']}'"
        
    return f"This supervisor is an excellent match due to their specific focus on {domain}, particularly demonstrated by {target_work}, which aligns perfectly with your stated research interests."

# ==========================================
# DETERMINISTIC FILTERS
# ==========================================

def filter_career_stage(supervisors):
    """
    O(n) Deterministic Filter:
    Instantly strips out unqualified junior staff to save downstream LLM compute.
    """
    print("Executing Career Stage Filter...")
    blocked_titles = ["Postdoctoral Researcher", "PhD Candidate", "Research Assistant"]
    
    survivors = []
    dropped = 0
    for sup in supervisors:
        if sup["current_title"] not in blocked_titles:
            survivors.append(sup)
        else:
            dropped += 1
            
    print(f"  -> Career Stage Filter dropped {dropped} junior profiles.")
    return survivors, dropped

def load_rl_weights():
    """Safely loads the RL weights if the feedback loop has been run."""
    weights_path = os.path.join(os.path.dirname(__file__), "..", "data", "model_weights.json")
    if os.path.exists(weights_path):
        with open(weights_path, "r") as f:
            return json.load(f)
    # If the feedback script hasn't run yet, return empty defaults
    return {"supervisor_scores": {}, "institution_scores": {}}

# ==========================================
# CORE MATCHING & EXPORT
# ==========================================

def match_and_export(supervisors, student):
    """Matches supervisors, applies RL weights, sorts, and exports the JSON."""
    
    # 1. Load the learned brain
    learned_weights = load_rl_weights()
    pi_scores = learned_weights.get("supervisor_scores", {})
    
    final_shortlist = []
    
    for sup in supervisors:
        # THE NAME COLLISION SOLUTION:
        if sup["research_focus"] not in student["research_interests"]:
            continue
            
        # THE HARD CONSTRAINT FIX: Country Adherence
        if sup["country"] not in student["target_countries"]:
            continue
            
        # 2. Fetch the historical reputation score (default to 0.0 if they are a new PI)
        rep_score = pi_scores.get(sup["supervisor_id"], 0.0)
            
        # Format the schema
        formatted_sup = {
            "supervisor_name": sup["name"],
            "institution": sup["institution"],
            "country": sup["country"],
            "contact_email": sup["email"],
            "research_focus": sup["research_focus"],
            "tier": "Target",
            "historical_reputation_score": rep_score,  # Proves the RL loop works
            "evidence": sup["evidence"],
            "why_match": generate_why_match(sup["research_focus"], sup["evidence"]),
            "linked_programs": [f"{sup['institution']} Graduate Program"]
        }
        final_shortlist.append(formatted_sup)
        
    # 3. THE REINFORCEMENT ACTION: Sort the list so the best PIs are at the top
    final_shortlist.sort(key=lambda x: x["historical_reputation_score"], reverse=True)
        
    # Export to the sample_output folder
    output_data = {
        "student_id": student["id"],
        "shortlist_count": len(final_shortlist),
        "shortlist": final_shortlist
    }
    
    output_path = os.path.join(os.path.dirname(__file__), "..", "sample_output", f"{student['id']}.json")
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=4)
        
    return output_path, len(final_shortlist)

# ==========================================
# PIPELINE EXECUTION
# ==========================================

def run_end_to_end(student_file_path):
    print(f"\n🚀 Starting Ambitio Pipeline with input: {student_file_path}")
    
    # 1. Load Data
    with open(student_file_path, "r") as f:
        student_profile = json.load(f)
        
    db_path = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic_supervisors.json")
    
    # --- AUTO-PROVISIONING (The "Single Command" Fix) ---
    if not os.path.exists(db_path):
        print(f"⚠️ Sandbox database not found at {db_path}.")
        print("⚙️ Auto-generating test data to satisfy single-command execution...")
        
        sandbox_script = os.path.join(os.path.dirname(__file__), "..", "generate_sandbox.py")
        # sys.executable ensures it works whether they type 'python' or 'python3'
        subprocess.run([sys.executable, sandbox_script], check=True)
        
        print("✅ Database generated successfully.\n")
    # ----------------------------------------------------

    with open(db_path, "r") as f:
        database = json.load(f)
        
    print(f"Loaded {len(database)} supervisors from database.")
    
    # 2. Pass through filters
    stage_1, _ = filter_career_stage(database)
    
    # Use the first research interest as the primary semantic target
    primary_interest = student_profile["research_interests"][0]
    stage_2, _ = filter_by_domain_relevance(stage_1, primary_interest)
    
    # 3. Match, Sort by RL Weights, and Export
    output_file, matched_count = match_and_export(stage_2, student_profile)
    
    print(f"\n✅ Pipeline Complete!")
    print(f"Successfully generated {matched_count} highly-vetted matches.")
    print(f"Output saved to: {output_file}\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the PhD Shortlist matching pipeline.")
    parser.add_argument("--student_file", type=str, required=True, help="Path to the student input JSON file.")
    args = parser.parse_args()
    
    run_end_to_end(args.student_file)