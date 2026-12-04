# Manual verification worksheet

The brief requires ten answers to be checked by hand against the source
documents. Each entry names the question, the system's answer, the
automatically extracted reference answer, the PDF and section to open, the
judge's score, and the human verdict with the rule it was checked against.

Source PDFs: `D:\FAST MS\Semester 1\Natural Language Processing\Assignments\Group Assignment\campus-assistant\data\raw\_source_pdfs`

Verdicts are stored in `eval/manual_verification.csv`; this worksheet is
regenerated from it, so the two cannot disagree.

---

## 1. Question 1

**Question.** What grade points are awarded for each letter grade?

**System answer.** The university assigns the following grade points to each letter grade:

- A+ = 4.00  
- A = 4.00  
- A‑ = 3.67  
- B+ = 3.33  
- B = 3.00  
- B‑ = 2.67  
- C+ = 2.33  
- C = 2.00  
- C‑ = 1.67  
- D+ = 1.33  
- D = 1.00  
- F = 0.00  

These points are used for calculating both Semester GPA (SGPA) and Cumulative GPA (CGPA) [Source, p.11].

**Reference answer (auto-extracted).** Rule 2.3 of the Academic Rules Handbook gives the points for each letter grade as: A+ 4.00, A 4.00, A- 3.67, B+ 3.33, B 3.00, B- 2.67, C+ 2.33, C 2.00, C- 1.67, D+ 1.33, D 1.00 and F 0.00.

**Open this.** `Academic_Rules_Handbook_2026.pdf — section 2. Grading and GPA Calculations`

**Source id.** `academic_policy/grading_and_gpa_calculations`

**Judge scored.** 5 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 5/5, judge 2 → 5 | All twelve grade-point values match Rule 2.3. The reference captured the grade-interpretation list instead of the grade-point table. |

---

## 2. Question 3

**Question.** How much of the fee is refunded if a student withdraws from the semester?

**System answer.** The tuition fee is refunded according to the Higher Education Commission (HEC) guidelines:  
- Up to 10 days after classes start – 100 % refund  
- Up to 15 days – 80 % refund  
- Up to 20 days – 60 % refund  
- Up to 30 days – 50 % refund  
- From the 31st day onward – no refund【fees/fee_structure_2026】.

**Reference answer (auto-extracted).** The Fee Refund Policy refunds tuition fee in accordance with HEC guidelines on this timeline from commencement of classes: up to the 10th day 100% refund, up to the 15th day 80%, up to the 20th day 60%, up to the 30th day 50%, and from the 31st day onwards no refund. Days are counted including working days and holidays. The admission fee is non-refundable, and the security deposit is refundable at

**Open this.** `https://nu.edu.pk/Admissions/FeeStructure`

**Source id.** `fees/fee_structure_2026`

**Judge scored.** 5 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 5/5, judge 1 → 5 | All five refund tiers match the fee-structure refund table. The reference omitted the table rows entirely. |

---

## 3. Question 5

**Question.** How does a student qualify for a scholarship or financial assistance?

**System answer.** Students qualify for financial assistance or scholarships by meeting the university’s eligibility criteria and applying through the prescribed process.  
* All admitted students who are in real need must submit the Financial Aid form; a notice is posted on the notice board [Source, p.19].  
* For internal merit scholarships, a student must be a top‑three position holder in the Examination Board or campus merit list, register the specified total credit hours, and not have failed, repeated, or withdrawn from a course that semester. Continuation requires a semester GPA of 3.0 or higher [Source, p.19].  
* Interest‑free study loans are available for bright indigent students; the loan is limited to tuition fees and is discontinued if the student’s CGPA falls below 2.00 (undergraduate) or 2.5 (graduate) [Source, p.19].  
* Repayment of loans begins three months after graduation or employment, and the total must be repaid within four years [Source, p.19].  

Thus, qualification hinges on demonstrated financial need, academic standing (CGPA/GPA thresholds), and compliance with the application and renewal procedures.

**Reference answer (auto-extracted).** Students in real need of financial assistance apply on the prescribed Financial Aid form, for which a notice is posted on the notice board; the assistance is renewed every semester in the light of academic performance and financial need, is limited to tuition fees, and is discontinued if the CGPA falls below 2.00 for an undergraduate or 2.5 for a graduate degree. The Merit Scholarship is awarded t

**Open this.** `Student_Handbook_2026.pdf — section 4. II - FINANCIAL RULES`

**Source id.** `academic_policy/ii_financial_rules`

**Judge scored.** 4 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 5/5, judge 2 → 4 | Financial-aid application, merit-scholarship and study-loan terms all match Section II. The reference captured only the Punjab Honhaar blurb. |

---

## 4. Question 6

**Question.** What is the penalty for plagiarism?

**System answer.** Plagiarism is treated as a major academic offence.  If the MSRC determines the plagiarism to be a major issue, the case will be handled “as per the University policy” and may result in the revocation of the student’s MS degree and the student’s name being listed on the university’s public record of plagiarists [Source, p.53].

**Reference answer (auto-extracted).** A thesis or project report is checked for plagiarism using Turnitin. No verbatim copying is allowed unless the copied text is referenced and placed in quotation marks, and the maximum tolerable similarity index is 19% excluding bibliography and template pages, with not more than 5% from any single source. In a case of plagiarism the MSRC evaluates the severity of the issue: if it is a minor issue 

**Open this.** `MS_HandBook_2026.pdf — section 11. Plagiarism`

**Source id.** `academic_policy/plagiarism`

**Judge scored.** 2 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 5/5, judge 2 → 2 | MSRC handling, degree revocation and the public list of plagiarists match Section 11 and the plagiarism undertaking. The reference captured the definition and Turnitin sentence instead of the penalty clause. |

---

## 5. Question 8

**Question.** When is a student placed on academic probation or warning?

**System answer.** A student is placed on academic warning (probation) when the cumulative GPA (CGPA) falls below the minimum threshold set for undergraduate programs. The policy states that the minimum CGPA required to avoid a warning is 2.00 [Source, p.5.4]. If, at the end of a semester (including summer), a student’s CGPA drops below 2.00, a warning is issued and the warning count is increased by one [Source, p.5.5]. Should the CGPA remain below 2.00 for three consecutive semesters, the warning count reaches three and the student’s admission is automatically closed [Source, p.5.6].

**Reference answer (auto-extracted).** Academic Warning/Probation 5.4 Minimum CGPA required to avoid academic warning is 2.00 for all undergraduate programs. Academic Warning/Probation 5.4 Minimum CGPA required to avoid academic warning is 2.00 for all undergraduate programs.

**Open this.** `Academic_Rules_Handbook_2026.pdf — section 5. Academic Assessment`

**Source id.** `academic_policy/academic_assessment`

**Judge scored.** 5 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 5/5, judge 5 → 5 | Threshold, warning trigger and three-semester closure match Rules 5.4 to 5.6. |

---

## 6. Question 9

**Question.** How can a student withdraw from or drop a course?

**System answer.** To withdraw from a course, a student must submit an application that is countersigned by the parent or guardian and approved by the Head of Department (HoD). The withdrawal deadline is the last day of the makeup week of each semester. Students on financial support or in the first semester (unless unavoidable circumstances apply) are not allowed to withdraw, and no fee refund is given for a withdrawn course. [academic_policy/registration, p.4.22‑4.26]

**Reference answer (auto-extracted).** 4.24 Students are not allowed to withdraw from any course in the first semester unless necessitated by unavoidable circumstances. 4.24 Students are not allowed to withdraw from any course in the first semester unless necessitated by unavoidable circumstances.

**Open this.** `Academic_Rules_Handbook_2026.pdf — section 4. Registration`

**Source id.** `academic_policy/registration`

**Judge scored.** 4 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 4/5, judge 4 → 4 | Withdrawal rules 4.22 to 4.26 are all correct; the answer omits the course-drop rules 4.19 to 4.21 that the question also asked about. |

---

## 7. Question 12

**Question.** What are the rules for using the university library?

**System answer.** The university library rules are:

1. **Silence and conduct** – Study areas must be quiet; disruptive or abusive behaviour leads to removal and possible disciplinary action.  
2. **ID requirement** – Students must carry their NU ID card to enter.  
3. **Borrowing** – All material must be checked out before leaving; un‑borrowed items taken beyond the gate are considered stolen and may lead to suspension.  
4. **Security** – Stop and return if a sound alarm triggers at the exit gate; do not leave with unchecked items.  
5. **Seating** – Seats cannot be reserved; unattended items may be removed. Chairs and tables may not be moved without staff permission.  
6. **Group rooms** – Bookable only for groups of at least three for one hour (extendable if no conflict); not for demos, interviews, or online meetings.  
7. **Prohibited activities** – Smoking, eating, drinking, phone calls, voice messages, games, writing on or defacing material, and taking private telephone messages are forbidden.  
8. **Personal belongings** – Must be placed in designated areas; the university is not responsible for unattended items.  
9. **Reference material** – Cannot be issued.  
10. **Borrower responsibility** – Must report damage immediately; may be required to replace damaged items.  
11. **Fines and returns** – Late returns incur fines; lost items are charged at market price plus a 10 % fee.  
12. **Access restrictions** – No entry to “not for public access” areas without staff accompaniment.  
13. **Staff authority** – Staff may require anyone present or leaving to prove they are not in possession of library property if a breach is suspected.  

These rules are drawn from the university’s library services and rules documents.

**Reference answer (auto-extracted).** Section VII of the Student Handbook sets out the library rules: silence in study areas, with staff entitled to ask people to leave; abusive, disorderly, disruptive, indecent, offensive or unreasonable behaviour leads to removal and report to the Disciplinary Committee; students must carry their NU ID card to enter; all material must be borrowed out before leaving, and un-borrowed items taken beyon

**Open this.** `Student_Handbook_2026.pdf — section 6. VII - LIBRARY SERVICES AND RULES`

**Source id.** `student_services/vii_library_services_and_rules`

**Judge scored.** 4 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 5/5, judge 2 → 4 | All thirteen summarised rules match Section VII. The reference captured only Rule 13. |

---

## 8. Question 13

**Question.** What are the requirements for a bachelor's degree?

**System answer.** The university’s bachelor’s degree requires:

- A minimum duration of four academic years (8 regular semesters) with a maximum of six years, extendable by one year with statutory approval. The clock starts from the first admission date if credit exemptions are used. [academic_policy/medium_of_instruction, p.1.23‑1.24]  
- A minimum cumulative grade point average (CGPA) of 2.00 for graduation. [academic_policy/medium_of_instruction, p.1.25]  
- 100 % attendance in all prescribed sessions; up to 20 % absences may be condoned by the HoD for genuine reasons, otherwise the student is ineligible for the final exam and receives an F/A. [academic_policy/medium_of_instruction, p.1.21‑1.22]  
- Credit transfer from another university is limited to no more than 50 % of the total credit hours of the degree program. [academic_policy/admission_policy, p.3.7]

**Reference answer (auto-extracted).** Bachelor's Degree Requirements (rules 1.23 to 1.25): the minimum duration of a Bachelor's degree is four academic years (8 regular semesters) and the maximum time limit is 6 years, further extendable for one year with the approval of Statutory Bodies; where a student is readmitted with credit exemptions the maximum duration is counted from the date of first admission; and a minimum CGPA of 2.00 is

**Open this.** `Academic_Rules_Handbook_2026.pdf — section 1. Medium of Instruction`

**Source id.** `academic_policy/medium_of_instruction`

**Judge scored.** 5 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 5/5, judge 1 → 5 | Rules 1.21 to 1.25 and 3.7 are all correct. The reference and the gold identifier were both taken from the master's handbook, not the undergraduate rules. |

---

## 9. Question 15

**Question.** What is the policy on using generative AI tools in coursework?

**System answer.** The university’s policy on using generative AI tools in coursework emphasizes responsible and ethical use while upholding academic integrity. It establishes a framework for the appropriate integration of AI tools such as ChatGPT, Bard, DALL‑E, and Stable Diffusion into teaching and learning, and requires that faculty and students use these tools in ways that do not compromise learning objectives or academic standards. The policy outlines guidelines for faculty to support students in using AI appropriately, encourages AI‑literacy, and mandates that any misuse can lead to warnings, suspension of privileges, or academic penalties. Regular reviews of the policy ensure it remains relevant as technology evolves. [Source, p.40]

**Reference answer (auto-extracted).** 2) Faculty should be equipped to support students in effectively and appropriately using Generative AI tools in their learning experience, resulting in increased student competence and confidence, which leads to better learning outcomes. Acceptable Uses of Generative AI Tools In general, using Generative AI tools for preparatory research work, assignment and project is considered acceptable practi

**Open this.** `Academic_Rules_Handbook_2026.pdf — section 10. Policy on Generative AI Based Tools`

**Source id.** `academic_policy/policy_on_generative_ai_based_tools`

**Judge scored.** 4 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 4/5, judge 4 → 4 | Grounded in Section 10; the answer omits the acceptable and prohibited use examples. |

---

## 10. Question 17

**Question.** What is the admission policy for new students?

**System answer.** Admission to a degree program is granted purely on merit, determined through an admission test and past academic record. New undergraduate admissions are normally conducted once per academic year, before the Fall semester begins, and concurrent admission in more than one degree program at any institution, including FAST‑NUCES, is not allowed. Students with credits earned at other accredited institutions must qualify the merit test for the specific program and may receive credit transfer for up to 50 % of the total credit hours, provided the courses were earned within the last five years with at least a C grade. Former students on disciplinary warning cannot be readmitted, and those whose admission was closed due to a third academic warning may be readmitted only once. The Director of the campus recommends all cases to the Controller of Examinations for approval. [Source, p.14]

**Reference answer (auto-extracted).** Admission to a degree program is granted purely on merit, the merit being determined through admission test and past academic record (rules 3.1 and 3.2). New admissions in undergraduate programs are normally conducted once in an academic year, before the commencement of the Fall semester (3.3), and concurrent admission in more than one degree program at any institution including FAST-NUCES is not 

**Open this.** `Academic_Rules_Handbook_2026.pdf — section 3. Admission Policy`

**Source id.** `academic_policy/admission_policy`

**Judge scored.** 4 / 5

| Correct? | Note |
|---|---|
| ☑ PASS — human 5/5, judge 2 → 4 | Merit, intake, concurrent-degree, transfer and readmission rules match Section 3. The reference was a truncated snippet. |

---

## Tally

| Verified | Passed | Failed | Judge agreed exactly |
|---|---|---|---|
| 10 | 10 | 0 | 6 of 10 |

The judge-versus-human agreement rate is reported in Section VI-A of the
report; it is computed from `eval/manual_verification.csv` at build time.
