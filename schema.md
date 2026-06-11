# Output JSON Schema

This system produces a single JSON file per student containing their finalized PhD shortlist. The output guarantees 100% adherence to the student's target countries and research domains.

## Structure
* `student_id` (string): The unique identifier for the applicant.
* `shortlist` (array of objects): The highly-filtered list of recommended supervisors.

## Supervisor Object Definition
Each object in the `shortlist` array adheres to the following schema:
* `supervisor_name` (string): Full name of the PI.
* `institution` (string): Current university or research institute.
* `country` (string): Geographical location (strictly validated against student preferences).
* `contact_email` (string): Email address (if obtainable).
* `research_focus` (string): The specific sub-domain matching the student's interest.
* `tier` (string): Categorization of the application (e.g., "Target").
* `evidence` (object): 
  * `papers` (array of objects): Relevant publications (requires `title` and `url`).
  * `grants` (array of objects): Relevant funding (requires `title` and `amount`).
* `why_match` (string): A 2-3 sentence personalized rationale explicitly citing the PI's paper/grant and mapping it to the student's stated interests.
* `linked_programs` (array of strings): Known open vacancies or relevant department PhD programs.



## Input JSON Schema (Student Profile)

The pipeline expects a single JSON file representing the student's profile, containing structured data extracted from their application, resume, and introductory call.

### Structure
* `id` (string): The unique internal identifier for the applicant (e.g., "STU_106419").
* `education_history` (array of objects): Past academic qualifications.
  * `degree` (string): Specific degree awarded (e.g., "MSc Clinical Psychology").
  * `institution` (string): University name.
  * `grades` (string): Academic standing or GPA.
  * `thesis` (string): Title or topic of the culminating research project.
* `skills` (array of strings): Technical and soft skills (e.g., "Python", "Qualitative Analysis").
* `projects` (array of strings): Notable academic or professional projects.
* `publications` (array of strings): Citations of authored or co-authored research.
* `research_interests` (array of strings): 3–5 macro or micro domains the student wishes to pursue. The system uses index `[0]` as the primary semantic anchor for matching.
* `target_countries` (array of strings): **[Hard Constraint]** Geographic boundaries for the PhD search (e.g., ["United States", "United Kingdom"]).
* `target_intake` (string): Desired start date (e.g., "Fall 2027").
* `intro_call_summary` (string): Free-text notes taken by an advisor during the intake interview.
* `raw_resume_text` (string): Unstructured text dump of the student's CV for potential LLM extraction.