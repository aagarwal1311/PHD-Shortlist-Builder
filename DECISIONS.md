# System Architecture & Design Decisions

## Overview

The goal of this project is to recommend suitable PhD supervisors while minimizing incorrect matches. During development, I found that most matching errors came from noisy academic data, such as junior researchers being listed as supervisors, researchers with similar names, or keyword-based matches from unrelated domains.

To address these issues, I designed the pipeline in two stages:

1. **Rule-Based Filtering** – removes clearly unsuitable candidates using simple checks.
2. **Semantic Validation** – applies LLM-based analysis only to candidates that pass the initial filters.

This approach reduces unnecessary computation while maintaining recommendation quality.

---

## 1. Filtering Junior Researchers

### Problem

Research databases often contain PhD students and postdoctoral researchers who appear as authors on papers but are not eligible to supervise PhD students.

### Decision

I use title-based filtering to exclude researchers whose positions indicate they are not independent supervisors. Examples include:

* PhD Candidate
* Doctoral Researcher
* Postdoctoral Researcher

### Reasoning

Checking titles is significantly cheaper than running LLM analysis on every profile and removes many false positives early in the pipeline.

---

## 2. Distinguishing PI Grants from Personal Fellowships

### Problem

Having a grant does not necessarily mean a researcher can fund a new PhD student. Many grants are personal fellowships intended only for the researcher's own salary.

### Decision

The system examines grant titles and flags funding sources containing terms such as:

* Fellowship
* Studentship
* MSCA

These grants are not treated as evidence that the researcher is currently able to recruit students.

### Reasoning

This prevents the system from incorrectly assuming that every funded researcher is actively hiring.

---

## 3. Preventing Cross-Domain Keyword Matches

### Problem

Keyword matching alone can produce incorrect results. For example, a search for "trauma" may match both Clinical Psychology and History researchers.

### Decision

Before comparing specific keywords, the system classifies each researcher's broader academic domain using publication information.

Examples include:

* Computer Science
* Medicine
* Humanities
* Psychology

Researchers whose domains do not align with the student's target area are filtered out.

### Reasoning

This reduces false matches caused by shared terminology across different disciplines.

---

## 4. Handling Researcher Name Collisions

### Problem

Many researchers share identical names in academic databases.

### Decision

Identity matching uses two attributes:

1. Researcher name
2. Classified research domain

Both attributes must align before records are considered a valid match.

### Reasoning

Using domain information alongside names reduces the risk of combining information from different researchers.

---

## 5. Extracting Eligibility Requirements from Job Advertisements

### Problem

PhD advertisements often contain eligibility restrictions written in natural language, such as citizenship or residency requirements.

### Decision

The advertisement text is passed to an LLM prompt that extracts eligibility information and determines whether international applicants are allowed.

### Reasoning

Rule-based methods are often unreliable for interpreting free-text requirements, while LLMs can better capture the intent of the advertisement.

---

## 6. Applying Geographic Constraints

### Problem

Students may only be interested in studying in specific countries.

### Decision

Country preferences are treated as hard constraints. Any supervisor outside the student's selected locations is removed from the final recommendation list.

### Reasoning

Location preferences are explicit requirements rather than ranking factors and should therefore be enforced strictly.

---



## 7. Feedback-Based Ranking (BONUS PART OF ASSESSMENT)

### Problem

Two supervisors may appear equally suitable based on research interests, but their responsiveness to students can differ significantly.

### Decision

The system includes a lightweight feedback module that uses historical outcomes stored in `student_feedbacks.csv`.

Example outcomes include:

* Accepted
* Interview Offered
* Positive Reply
* No Response
* Not Recruiting

Each outcome contributes to a reputation score that is stored in `model_weights.json`.

### Reasoning

Past interaction history provides additional signal beyond research similarity. Supervisors who have historically responded positively can be ranked higher than those who rarely engage with applicants.

---

## Design Philosophy

The primary design principle throughout this project was to prioritize recommendation quality over recommendation volume. Instead of maximizing the number of suggested supervisors, the system focuses on removing common sources of incorrect matches before generating the final ranked list.

This combination of rule-based filtering, semantic validation, and feedback-based ranking helps produce recommendations that are both relevant and practical for prospective PhD applicants.
