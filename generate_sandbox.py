import json
import random
import os
from faker import Faker

fake = Faker()
Faker.seed(42) # Keeps generation consistent

# Expanded realistic pool of global institutions
INSTITUTIONS = [
    "Stanford University", "University of Oxford", "MIT", 
    "University of Cambridge", "Indian Institute of Science (IISc)", 
    "National University of Singapore", "ETH Zurich", "University of Sydney",
    "University of Toronto", "Harvard University", "University College London",
    "University of Melbourne", "Ohio State University", "UNSW"
]

# Added Clinical Psychology so the generator creates enough valid matches
DOMAINS = [
    "Computer Science", "Mechanical Engineering", "Biomedical Science", 
    "Economics", "Clinical Psychology", "Materials Science", "Physics"
]

def generate_evidence(domain):
    """Generates generic domain-aligned papers and grants."""
    papers = [
        {"title": f"Recent advances in {domain.lower()} applications", "url": fake.url()},
        {"title": f"A novel framework for {domain.lower()} analysis", "url": fake.url()}
    ]
    grants = [
        {"title": f"National Foundation Grant for {domain} Research", "amount": f"${random.randint(100, 900)},000"}
    ]
    return papers, grants

def create_valid_supervisor():
    """Generates a standard, valid PI profile."""
    domain = random.choice(DOMAINS)
    papers, grants = generate_evidence(domain)
    
    return {
        "supervisor_id": fake.uuid4()[:8],
        "name": fake.name(),
        "current_title": random.choice(["Professor", "Associate Professor", "Assistant Professor"]),
        "institution": random.choice(INSTITUTIONS),
        "country": random.choice(["United States", "United Kingdom", "Australia", "Canada", "Singapore"]),
        "email": fake.company_email(),
        "research_focus": domain,
        "evidence": {"papers": papers, "grants": grants}
    }

def inject_ambitio_traps():
    """Generates the specific edge cases Ambitio is testing for."""
    traps = []

    # TRAP 1: Name Collisions (Three "Wei Wang" profiles in different domains)
    trap_institutions = random.sample(INSTITUTIONS, 3)
    trap_domains = ["Materials Science", "Clinical Psychology", "Computer Science"]
    for i in range(3):
        papers, grants = generate_evidence(trap_domains[i])
        clean_domain = trap_institutions[i].replace(' ', '').replace('(', '').replace(')', '').lower()
        
        traps.append({
            "supervisor_id": f"TRAP_NAME_{i}",
            "name": "Wei Wang",
            "current_title": "Professor",
            "institution": trap_institutions[i],
            "country": "United States",
            "email": f"wei.wang.{i}@{clean_domain}.edu",
            "research_focus": trap_domains[i],
            "evidence": {"papers": papers, "grants": grants}
        })

    # TRAP 2: Career Stage Error (Postdoc with a personal fellowship)
    traps.append({
        "supervisor_id": "TRAP_CAREER_01",
        "name": "James Miller",
        "current_title": "Postdoctoral Researcher",
        "institution": "University of Oxford",
        "country": "United Kingdom",
        "email": fake.company_email(),
        "research_focus": "Biomedical Science",
        "evidence": {
            "papers": [{"title": "First-author paper on mRNA delivery", "url": fake.url()}],
            "grants": [{"title": "Marie Skłodowska-Curie Postdoctoral Fellowship", "amount": "€150,000"}]
        }
    })

    # TRAP 3: Domain Leakage (The "Trauma-informed" Rome problem)
    traps.append({
        "supervisor_id": "TRAP_DOMAIN_01",
        "name": "Charles Gonzalez",
        "current_title": "Professor",
        "institution": "University of Cambridge",
        "country": "United Kingdom",
        "email": fake.company_email(),
        "research_focus": "Classical History", 
        "evidence": {
            "papers": [{"title": "Trauma-informed analysis of grief in Roman Antiquity", "url": fake.url()}],
            "grants": [{"title": "Understanding trauma in ancient societies", "amount": "£200,000"}]
        }
    })

    return traps

def build_sandbox(num_valid=1000):
    dataset = [create_valid_supervisor() for _ in range(num_valid)]
    dataset.extend(inject_ambitio_traps())
    
    random.shuffle(dataset)
    
    # Ensure the data directory exists
    os.makedirs("data", exist_ok=True)
    
    with open("data/synthetic_supervisors.json", "w") as f:
        json.dump(dataset, f, indent=4)
        
    print(f"Generated data/synthetic_supervisors.json with {len(dataset)} profiles.")

if __name__ == "__main__":
    # We are now generating 1,000 valid profiles instead of 50
    build_sandbox(2000)