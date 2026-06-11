# PhD Supervisor Matching Engine

## Overview

This project implements a PhD supervisor recommendation pipeline that matches a student's research interests and preferences with suitable academic supervisors.

The main objective is to improve recommendation quality by filtering out common sources of incorrect matches such as:
* Junior researchers who cannot supervise PhD students
* Researchers from unrelated academic domains
* Author name collisions in academic databases
* Supervisors outside the student's preferred countries
* Positions with eligibility restrictions

The final output is a ranked JSON list of supervisors that satisfy the student's constraints and research interests.

---

## Features

* Rule-based filtering for fast removal of unsuitable candidates
* Domain-aware matching to reduce cross-discipline errors
* Researcher identity validation using name and research area
* Geographic constraint enforcement
* Eligibility checking from free-text PhD advertisements
* Feedback-based ranking using historical interaction data
* Automatic database generation if supervisor data is unavailable

---

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

---

## Running the Pipeline

Run the matching engine using a student profile JSON file:

```bash
python src/main.py --student_file data/student_input.json
```

If the supervisor database does not exist, the system automatically generates the required synthetic data before running the matching process.

The generated shortlist is saved in the `sample_output/` directory.

---

## Pipeline Overview

The matching process consists of three stages:

### 1. Initial Filtering

Fast rule-based checks remove profiles that clearly do not satisfy requirements.

Examples:
* PhD candidates
* Postdoctoral researchers
* Geographic mismatches
* Researchers without valid supervisory status

### 2. Semantic Validation

The remaining candidates undergo semantic analysis to:
* Classify their research domain
* Compare research interests with the student profile
* Reduce keyword-based matching errors
* Resolve same-name researcher collisions

### 3. Feedback-Based Ranking (BONUS PART OF ASSESSMENT)

Historical student interaction data is used to adjust rankings.

Examples of feedback:

* Accepted
* Interview Offered
* Positive Reply
* No Response
* Not Recruiting

Researchers with better historical engagement receive higher recommendation scores.

---

## Repository Structure

```text
PHD_Shortlist_Builder/
├── data/
│   ├── student_input.json
│   ├── student_feedbacks.csv
│   ├── synthetic_supervisors.json
│   └── model_weights.json
│
├── sample_output/
│   └── STU_106419.json
│
├── src/
│   ├── main.py
│   └── feedback_loop.py
│
├── generate_sandbox.py
├── requirements.txt
├── DECISIONS.md
├── schema.md
└── README.md
```

---

## Input

The system accepts a student profile JSON containing information such as:

* Research interests
* Preferred countries
* Academic background
* Desired PhD field

Example:

```json
{
  "student_id": "STU_106419",
  "research_interests": ["Machine Learning", "Computer Vision"],
  "preferred_countries": ["USA", "UK"]
}
```

---

## Output

The output is a ranked JSON file containing recommended supervisors and supporting metadata.

Example:

```json
{
  "supervisor_name": "John Doe",
  "university": "Example University",
  "country": "USA",
  "match_score": 0.92
}
```

---

## Design Decisions

Important architectural decisions and trade-offs are documented in: `DECISIONS.md`
Topics covered include:
* Filtering junior researchers
* Grant validation
* Cross-domain matching issues
* Name collision handling
* Eligibility extraction
* Geographic constraints
* Feedback-based ranking

---

## Assumptions

* Supervisor data is generated synthetically for testing purposes.
* Feedback scores are used as a ranking signal rather than a hard filter.
* Country preferences are treated as mandatory constraints.
* Domain classification is used to reduce false-positive matches across disciplines.








