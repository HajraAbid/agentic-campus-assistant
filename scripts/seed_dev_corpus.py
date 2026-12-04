"""Seed the development corpus.

⚠️  THESE ARE PLACEHOLDER DOCUMENTS, NOT REAL UNIVERSITY POLICY.

They exist so the index, retrieval, agents and evaluation can all be built and
tested before the team has finished collecting the official FAST-NU PDFs. Every
file carries a PLACEHOLDER header. `data/raw/SOURCES.md` lists which real
document replaces each one.

BEFORE SUBMISSION: delete data/raw/*/, drop in the real extracted text, and
re-run `python retrieval/build_index.py`.

Usage:
    python scripts/seed_dev_corpus.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config

HEADER = "# PLACEHOLDER DOCUMENT — synthetic content for pipeline development only.\n\n"

OWNERS = ("hajra", "laiba", "ayesha", "horiya")

DOCS: list[tuple[str, str, str]] = [
    # ---------------------------------------------------------------- Laiba: fees
    ("laiba", "fee_schedule", """Semester Fee Structure

The semester fee for undergraduate programmes is charged at the start of each
semester and covers tuition, examination charges, library access and the student
services fee. For the Fall 2026 semester the undergraduate semester fee is
PKR 168,000 for BS Computer Science and BS Data Science programmes. The MS Data
Science semester fee is PKR 196,000.

The semester fee is payable in full before the first day of classes. Students
who register after the fee deadline are charged a late fee as described in the
Late Fee Policy. A semester fee once paid is not transferable to another
semester or another student.

The fee receipt must be retained. It is required for examination entry and for
issuance of the transcript at graduation. Fee statements are issued through the
student portal and reflect all charges and payments for the current semester."""),

    ("laiba", "per_credit_hour_rates", """Per Credit Hour Rates

Students taking fewer than twelve credit hours in a semester are billed on a per
credit hour basis instead of the flat semester fee. For Fall 2026 the
undergraduate per credit hour rate is RS 7,500 and the MS per credit hour rate
is RS 9,800.

The per credit hour rate applies to summer semester courses, to repeat courses
taken in excess of the normal load, and to students on an approved reduced load
for medical reasons. A student is considered full time at twelve or more credit
hours.

Credit hours for a course are listed in the course catalogue. A three credit
hour course meets for three hours per week over a sixteen week semester. Lab
courses are typically one or two credit hours. The billing credit hours always
follow the catalogue value and are not adjusted for the number of weeks a course
actually runs."""),

    ("laiba", "late_fee_policy", """Late Fee Policy

A late fee of RS 2,000 is charged if the semester fee is not received by the
published fee deadline. A second late fee of RS 5,000 is charged if the fee
remains unpaid fifteen days after the deadline.

A student whose fee is unpaid thirty days after the deadline is placed on fee
hold. While on fee hold the student cannot sit examinations, cannot register for
the next semester, and the result of the current semester is withheld.

The late fee is charged automatically by the finance system and cannot be waived
by the department. A written appeal may be submitted to the Registrar with
supporting documents within seven days of the charge. Appeals are decided by the
Fee Review Committee, which meets once a month.

Students who have received a scholarship or financial aid must still pay their
share of the fee by the deadline to avoid the late fee."""),

    ("laiba", "refund_policy", """Fee Refund Policy

A student who withdraws from the semester may claim a refund according to this
schedule, counted from the first day of classes.

Withdrawal within the first seven days: eighty percent of the semester fee is
refunded. Withdrawal between day eight and day fifteen: fifty percent is
refunded. Withdrawal between day sixteen and day thirty: twenty five percent is
refunded. Withdrawal after day thirty: no refund is payable.

Only the tuition component is refundable. The examination charge, library fee
and student services fee are non-refundable in all cases.

A refund claim must be filed on the prescribed form with the finance office
within fifteen days of the withdrawal being approved. Refunds are processed by
bank transfer within six to eight weeks. The refund is made to the student's own
account, not to a third party."""),

    ("laiba", "scholarship_policy", """Merit Scholarship Policy

A merit scholarship of twenty five percent of the semester fee is awarded to
students who achieve a semester GPA of 3.70 or above while carrying a full load
of at least fifteen credit hours.

The scholarship is awarded automatically after the result is declared and is
applied to the following semester's fee. It is not paid in cash and cannot be
carried forward if the student takes a semester off.

To retain the scholarship a student must maintain a CGPA of 3.50 and must not
receive any disciplinary penalty. A student whose GPA falls below 3.70 in any
semester loses the scholarship for the following semester but may regain it.

Need based scholarships are assessed separately and require an income
certificate, a household statement and an interview. A student may hold only one
scholarship at a time; where more than one is offered the larger award applies."""),

    ("laiba", "payment_procedure", """Fee Payment Procedure

Fees are paid by bank deposit or online transfer to the university collection
account. The challan form is generated from the student portal and carries the
student roll number and the semester code.

Cash payment at the counter is not accepted. Payment must be made from a bank
account in the student's own name or in the name of a parent or guardian. Third
party payments require written authorisation from the Registrar.

After payment the bank stamped challan or the transfer reference must be
uploaded to the portal within three working days. The finance office reconciles
payments weekly, and a payment not reflected on the portal after seven days
should be reported with the receipt.

The fee deadline for Fall 2026 is 15 August 2026. The deadline for Spring 2027
is 10 January 2027. Deadlines are not extended for late admission or late
registration."""),

    ("laiba", "financial_aid", """Financial Aid

Financial aid is available to students who cannot meet the full fee from family
income. Aid is assessed on household income, number of dependents, and any
documented medical or hardship circumstances.

Applicants submit the aid form, the previous year's income tax return or an
affidavit of income, a household statement, and a letter explaining the
circumstances. Applications are reviewed once per semester by the Financial Aid
Committee.

Awards range from twenty five to seventy five percent of the tuition component.
Aid is not available for the examination charge or the student services fee.

A student receiving aid must maintain a CGPA of 2.50 and must pass at least
seventy percent of the registered credit hours each semester. Failure to meet
either condition results in the aid being withdrawn for the following semester.
Reapplication is permitted after one semester."""),

    ("laiba", "fee_deadlines", """Fee Deadlines and Consequences

The fee deadline for each semester is published in the academic calendar and on
the student portal. Fall 2026 semester fee is due on 15 August 2026. Spring 2027
semester fee is due on 10 January 2027. Summer semester fee is due on 1 June.

A student who misses the deadline is charged the first late fee of RS 2,000
immediately. If the fee is still unpaid fifteen days after the deadline the
second late fee of RS 5,000 applies. Thirty days after the deadline the student
is placed on fee hold.

Fee hold blocks registration for the next semester and withholds the current
semester result. Release from fee hold requires payment in full including all
late fees.

Students who expect to be unable to pay on time should contact the finance
office before the deadline to discuss an instalment arrangement. Instalments
must be approved in advance; they are not offered after the deadline passes."""),

    # -------------------------------------------------------------- Ayesha: academic
    ("ayesha", "attendance_policy", """Attendance Policy

Attendance is compulsory in all courses. A student must attend at least seventy
five percent of the scheduled classes in each course to be eligible to sit the
final examination.

Attendance is counted per course, not per semester. A student meeting the
requirement in five courses and falling short in one is eligible in five and
barred in the one.

Absences for medical reasons may be condoned on production of a certificate from
a registered medical practitioner, submitted within seven days of return.
Condoned absences do not count toward the seventy five percent calculation but
also do not require make up.

A student below seventy five percent is awarded an F grade in that course
regardless of examination performance. The grade appears on the transcript and
the course must be repeated. There is no discretionary waiver; the Registrar may
act only on a documented medical emergency."""),

    ("ayesha", "grading_policy", """Grading Policy and Grade Points

Letter grades and grade points are A plus and A = 4.00, A minus = 3.67,
B plus = 3.33, B = 3.00, B minus = 2.67, C plus = 2.33, C = 2.00,
C minus = 1.67, D plus = 1.33, D = 1.00, and F = 0.00.

A grade of F earns no credit hours. A student must repeat any course in which an
F is awarded, and the repeat attempt replaces the F in the CGPA calculation. The
original F remains visible on the transcript with an R marker.

The GPA for a semester is the credit weighted average of grade points across
courses taken in that semester. The CGPA is the credit weighted average across
all semesters. Both are computed to two decimal places.

A grade of I for incomplete may be awarded only where a student has completed at
least seventy percent of the coursework and has a documented reason. An
incomplete must be cleared within four weeks of the result being declared."""),

    ("ayesha", "exam_rules", """Examination Rules

A student must carry the university identity card and the fee receipt to every
examination. Entry is refused without both.

Examinations begin ten minutes after the scheduled start time. A student
arriving more than twenty minutes late is not admitted. No student may leave the
hall in the first thirty minutes or the last fifteen minutes.

Only pens, pencils, erasers and a non programmable calculator are permitted.
Mobile phones must be switched off and deposited at the front of the hall. A
phone found at the desk is treated as an attempt to use unfair means.

Unfair means includes copying, communicating with another candidate, possession
of unauthorised material, and impersonation. A confirmed case results in an F
grade in the course and referral to the Disciplinary Committee.

A student who misses a final examination for a medical reason may apply for a
make up examination within five days, with supporting evidence."""),

    ("ayesha", "promotion_probation", """Promotion and Academic Probation

A student is promoted to the next semester if the semester GPA is 2.00 or above.
A student whose semester GPA falls below 2.00 is placed on academic probation
for the following semester.

While on probation a student may carry a maximum of twelve credit hours and must
meet the advisor once every two weeks. Probation is lifted when the semester GPA
returns to 2.00 or above.

A student who remains on probation for two consecutive semesters is dismissed
from the programme. A dismissed student may appeal to the Academic Council
within thirty days; reinstatement is granted only in exceptional documented
cases.

A student whose CGPA falls below 2.00 at any point cannot graduate and must
repeat courses to raise the CGPA. The minimum CGPA for graduation is 2.00 for
undergraduate programmes and 2.50 for MS programmes."""),

    ("ayesha", "degree_requirements", """Degree Requirements

The BS Computer Science degree requires a minimum of 130 credit hours. The BS
Data Science degree requires 132 credit hours. Both require a CGPA of at least
2.00 and completion of all compulsory courses.

The MS Data Science degree requires 30 credit hours, comprising 24 credit hours
of coursework and a 6 credit hour thesis, or 30 credit hours of coursework for
the non thesis option. The minimum CGPA for the MS degree is 2.50.

Every undergraduate student must complete a final year project of six credit
hours over two semesters. The project is assessed by a panel and must be
defended publicly.

A student may transfer up to thirty percent of the required credit hours from a
recognised institution, subject to equivalency review by the department. Grades
from transferred courses are shown on the transcript but are not counted in the
CGPA.

Graduation requires clearance from the library, the hostel and the finance
office."""),

    ("ayesha", "course_withdrawal", """Course Withdrawal

A student may withdraw from a course without academic penalty during the add or
drop period, which closes at the end of the second week of the semester. A
withdrawn course does not appear on the transcript.

After the add or drop period and until the end of the tenth week a student may
withdraw with a W grade. The W appears on the transcript but is not counted in
the GPA. Withdrawal after the tenth week is not permitted except on documented
medical grounds approved by the Registrar.

Withdrawal must bring the student's load to at least twelve credit hours for
undergraduate students, or nine for MS students. A student withdrawing below the
minimum load needs Dean approval and becomes part time.

Withdrawing from a course does not reduce the semester fee unless the withdrawal
happens within the first seven days, in which case the refund policy applies.

A student may withdraw from the same course at most twice."""),

    ("ayesha", "plagiarism_policy", """Academic Integrity and Plagiarism

Plagiarism is presenting the work of another person as one's own. It includes
copying text without attribution, submitting work written by someone else, and
reusing work submitted for another course.

All written submissions are screened by similarity detection software. A
similarity index above twenty percent is referred for review. A high index is
not by itself proof of misconduct and is assessed by the course instructor.

A confirmed first offence results in a zero on the assessment and a written
warning placed on file. A confirmed second offence results in an F grade in the
course. A third offence results in dismissal from the programme.

Group work must show individual contribution. Presenting another group member's
section as your own within a group submission is also misconduct.

The Disciplinary Committee hears all cases. Students may bring a representative
and may appeal to the Academic Council within fifteen days."""),

    ("ayesha", "result_recheck", """Result Declaration and Rechecking

Results are declared within four weeks of the last examination of the semester
and are published on the student portal. A printed transcript is issued on
request after the fee is cleared.

A student may request a recheck of any paper within fifteen days of the result
being declared, on payment of a recheck fee of RS 1,000 per paper. The recheck
verifies that all questions were marked, that the marks were added correctly,
and that the grade was computed correctly.

A recheck does not involve re-evaluating the quality of an answer. Where a
marking error is found the grade is corrected and the recheck fee is refunded.

Where a student believes the marking was substantively unfair they may apply for
a review by a second examiner. A review requires the written support of the
course instructor and is granted at the discretion of the Head of Department.

Corrected grades are reflected in the CGPA of the semester in which the course
was taken."""),

    # ------------------------------------------------------------- Horiya: calendar
    ("horiya", "semester_calendar", """Academic Calendar Fall 2026

The Fall 2026 semester begins on 1 September 2026 with orientation on 31 August
2026. Classes run from 1 September to 18 December 2026.

The add or drop period closes on 12 September 2026. Course withdrawal with a W
grade closes on 7 November 2026.

Midterm examinations are held from 27 October to 31 October 2026. Final
examinations begin on 21 December 2026 and end on 31 December 2026. Results are
declared on 25 January 2027.

The semester break runs from 1 January 2027 to 8 February 2027. The Spring 2027
semester begins on 9 February 2027.

Public holidays falling inside the semester are listed separately and do not
count as teaching days. Where a class is cancelled for a holiday it is not
rescheduled unless the course instructor arranges a make up."""),

    ("horiya", "registration_window", """Course Registration

Registration for each semester opens three weeks before the semester begins and
closes on the first day of classes. For Fall 2026 registration opens on 11
August 2026 and closes on 1 September 2026.

Students register through the student portal. A student with an outstanding fee
balance or an academic hold cannot register.

Undergraduate students normally register for fifteen to eighteen credit hours
per semester. Twelve is the minimum for full time status and eighteen is the
maximum without Dean approval. A student on probation may register for at most
twelve credit hours.

MS students register for nine to twelve credit hours per semester.

A late registration fee of RS 3,000 applies to registration completed after the
window closes. Late registration is permitted only until the end of the add or
drop period.

Students are responsible for confirming that prerequisites are satisfied. The
system blocks registration where a prerequisite is not recorded as passed."""),

    ("horiya", "add_drop_policy", """Add and Drop Policy

The add or drop period for Fall 2026 runs from 1 September to 12 September 2026.
During this period a student may add a course, drop a course, or change a
section without academic penalty and without any entry on the transcript.

Adding a course after the second week requires the written approval of the
course instructor and the Head of Department. Approval is given only where the
student has attended the missed classes and is not below the attendance
threshold.

Dropping a course is subject to the minimum load rule. An undergraduate student
may not fall below twelve credit hours and an MS student may not fall below nine
without Dean approval.

The fee adjustment for a drop follows the refund policy and is calculated from
the first day of classes, not from the date of the drop.

Changes made after the add or drop period are processed as a withdrawal and
carry a W grade."""),

    ("horiya", "midterm_schedule", """Midterm Examination Schedule

Midterm examinations for Fall 2026 are held from 27 October to 31 October 2026.
Each paper is two hours long.

The detailed timetable is published on the student portal two weeks before the
examination period begins. Students must check the timetable for their own
section, as the same course may be examined at different times for different
sections.

A student with two papers scheduled at the same time must inform the examination
office at least seven days in advance so that a make up slot can be arranged.

Midterm results are communicated by the course instructor within two weeks of
the examination. Midterm marks typically contribute thirty to forty percent of
the final grade, as stated in the course outline.

A student who misses a midterm for a documented medical reason may request a
make up within five days. The make up is normally held in the week following the
midterm period."""),

    ("horiya", "final_exam_schedule", """Final Examination Schedule

Final examinations for Fall 2026 begin on 21 December 2026 and end on 31
December 2026. Each paper is three hours long.

The final timetable is published four weeks before the examinations begin.
Students must clear all dues before the timetable is issued; a student on fee
hold does not receive a timetable and cannot sit the examinations.

A student must have met the seventy five percent attendance requirement in a
course to be admitted to its final examination. Eligibility is published
alongside the timetable.

A student who misses a final examination for a documented medical reason may
apply for a make up examination within five days of the missed paper, with
evidence from a registered practitioner. Make up examinations are held in the
week of 5 January 2027.

Results are declared on 25 January 2027."""),

    ("horiya", "holidays", """Public and University Holidays

The university remains closed on the following days during the Fall 2026
semester.

Independence Day, 14 August 2026. Defence Day, 6 September 2026. Eid Milad un
Nabi, 25 September 2026. Iqbal Day, 9 November 2026. Quaid e Azam Day, 25
December 2026.

The semester break from 1 January 2027 to 8 February 2027 is not a holiday for
administrative staff, who remain available for fee and transcript matters.

Classes cancelled for a holiday are not automatically rescheduled. The course
instructor may arrange a make up session, which is announced on the learning
management system.

Laboratory sessions missed for a holiday are rescheduled by the laboratory
coordinator within two weeks.

Examinations are never scheduled on a public holiday. Where the published
timetable conflicts with a newly declared holiday the examination office issues
a revised date."""),

    ("horiya", "library_rules", """Library Rules

The library is open from 8:30am to 10:00pm on weekdays and from 10:00am to
6:00pm on Saturday. It is closed on Sunday and on public holidays.

Undergraduate students may borrow up to four books for fourteen days. MS
students may borrow up to eight books for twenty one days. Reference works,
journals and theses may not be taken out.

A book returned late is charged RS 50 per day. A book lost must be replaced or
paid for at the current market price plus a processing charge of RS 500.

The library provides access to IEEE Xplore, ACM Digital Library, Springer and
ScienceDirect through the campus network. Remote access is available using the
student portal credentials.

Discussion rooms may be booked for up to two hours at the circulation desk.
Silence is required in the reading areas. Food and drink are not permitted.

A student with an outstanding library fine cannot obtain a transcript or a
graduation clearance."""),

    ("horiya", "hostel_rules", """Hostel Rules

Hostel accommodation is allocated for the academic year and is renewed each
semester on payment of the hostel fee. The hostel fee for Fall 2026 is RS 45,000
per semester, payable with the semester fee.

Residents must return to the hostel by 10:00pm on weekdays and 11:00pm on
Saturday. A resident staying out overnight must inform the warden in writing
before 6:00pm.

Visitors are permitted in the common room between 4:00pm and 8:00pm. Visitors
are not permitted in residential corridors at any time.

Cooking in rooms, keeping pets, and smoking are prohibited. Electrical
appliances other than laptops and phone chargers require warden approval.

A resident causing damage is charged for repair. Repeated disciplinary
violations result in loss of hostel accommodation without refund.

A resident vacating mid semester is refunded the hostel fee pro rata from the
date of vacating, less one month's charge."""),

    ("horiya", "lms_portal", """Learning Management System

Course material, announcements, assignments and grades are published on the
learning management system. Students are expected to check it daily.

Assignment submission is through the learning management system only. Work sent
by email is not accepted unless the instructor states otherwise in the course
outline. The system closes submissions automatically at the deadline.

A submission that fails for a technical reason must be reported to the
instructor within two hours of the deadline with a screenshot of the error.
Reports made after that window are not considered.

Course discussion forums are moderated by the teaching assistant. Posts should
be course related. Harassment or sharing of solutions to assessment tasks is
treated as misconduct.

Marks are published on the portal after the instructor releases them. Any
discrepancy between the published mark and the returned paper should be raised
with the instructor before the result is declared.

The portal and the learning management system use the same credentials."""),

    ("horiya", "transcript_degree_audit", """Transcript and Degree Audit

A transcript is the official record of courses taken, grades awarded and the
CGPA. It is issued by the examination office on written request.

A student may request an official transcript on payment of RS 1,500 per copy.
Processing takes five working days. An urgent copy is available in two working
days on payment of RS 3,000.

A transcript is not issued while the student has an outstanding fee balance or a
library fine. Clearance from the hostel is also required for a final transcript.

The degree audit is a report in the student portal showing which requirements
have been met and which remain. Students in their final year should run the
audit each semester and raise any discrepancy with the department.

The degree certificate is issued at convocation. A student who completes
requirements may request a provisional certificate before convocation on payment
of RS 2,000."""),

    # --------------------------------------------------------------- Hajra: catalog
    ("hajra", "bs_cs_catalog", """BS Computer Science Programme

The BS Computer Science programme is a four year, eight semester programme
requiring 130 credit hours. It is offered by the Department of Computer Science.

The programme comprises a general education component of 30 credit hours
covering mathematics, physics, English and social sciences; a computing core of
60 credit hours; a domain elective component of 28 credit hours; and a final
year project of 6 credit hours.

Computing core courses include Programming Fundamentals, Object Oriented
Programming, Data Structures and Algorithms, Database Systems, Operating
Systems, Computer Networks, Software Engineering, Theory of Computation and
Artificial Intelligence.

Domain electives are chosen from streams including Machine Learning, Data
Science, Computer Vision, Natural Language Processing, Cyber Security and
Distributed Systems. A student must take at least five courses from one stream.

A grade of at least C is required in each core course to progress to courses
that depend on it."""),

    ("hajra", "bs_ds_catalog", """BS Data Science Programme

The BS Data Science programme is a four year, eight semester programme requiring
132 credit hours.

The programme comprises mathematics and statistics of 30 credit hours,
a data science core of 63 credit hours, domain electives of 33 credit hours and
a final year project of 6 credit hours.

Core courses include Programming for Data Science, Data Structures, Database
Systems, Probability and Statistics, Linear Algebra, Statistical Inference,
Machine Learning, Deep Learning, Big Data Analytics and Data Visualisation.

Electives are drawn from Natural Language Processing, Computer Vision, Time
Series Analysis, Recommender Systems, Business Analytics and Data Engineering.

The programme requires a minimum CGPA of 2.00 for graduation and a grade of at
least C in every core course.

Students must complete an internship of at least six weeks before registering
for the final year project."""),

    ("hajra", "ms_ds_core", """MS Data Science Core Courses

The MS Data Science programme requires 30 credit hours. The core component of
12 credit hours comprises four courses.

Advanced Machine Learning, 3 credit hours. Covers supervised and unsupervised
learning, model selection, regularisation and evaluation.

Statistical Foundations of Data Science, 3 credit hours. Covers estimation,
hypothesis testing and Bayesian inference.

Large Scale Data Systems, 3 credit hours. Covers distributed storage and
computing, stream processing and query optimisation.

Research Methods in Data Science, 3 credit hours. Covers literature review,
experimental design, academic writing and research ethics.

A student must obtain a grade of at least B in each core course. A grade below B
must be repeated before the student may register for the thesis.

The remaining 18 credit hours are elective, or 12 credit hours of elective plus
a 6 credit hour thesis."""),

    ("hajra", "ms_ds_electives", """MS Data Science Electives

Elective courses are offered in the areas of natural language processing,
computer vision, reinforcement learning, graph analytics and applied statistics.

Natural Language Processing covers text representation, sequence models,
transformer architectures, retrieval augmented generation and evaluation
methodology.

Computer Vision covers convolutional architectures, detection and segmentation,
and multimodal models.

Reinforcement Learning covers Markov decision processes, value and policy
methods, and deep reinforcement learning.

Graph Analytics covers graph representation, centrality, community detection and
graph neural networks.

Applied Statistics covers regression, multivariate methods and causal
inference.

Each elective is 3 credit hours and is assessed by assignments, a project and a
final examination. A minimum of eight students is normally required for an
elective to run in a given semester."""),

    ("hajra", "prerequisites", """Course Prerequisites

A prerequisite is a course that must be passed before another course may be
registered.

Programming Fundamentals is a prerequisite for Object Oriented Programming.
Object Oriented Programming is a prerequisite for Data Structures and
Algorithms. Data Structures and Algorithms is a prerequisite for Analysis of
Algorithms.

Database Systems requires Data Structures and Algorithms.
Operating Systems requires Computer Architecture.
Machine Learning requires Probability and Statistics and Linear Algebra.
Deep Learning requires Machine Learning.
Natural Language Processing requires Machine Learning.
Final Year Project requires completion of at least 90 credit hours and a CGPA
of 2.00.

A prerequisite is considered satisfied only when the grade awarded is C or
above. A D grade does not satisfy a prerequisite and the course must be
repeated.

The registration system blocks enrolment where a prerequisite is not recorded
as passed. Overrides are granted only by the Head of Department in exceptional
cases."""),

    ("hajra", "credit_hour_structure", """Credit Hour Structure

One credit hour corresponds to one hour of classroom instruction or two to three
hours of laboratory work per week over a sixteen week semester, plus the
examination period.

A typical three credit hour lecture course meets three times a week for fifty
minutes. A one credit hour laboratory meets once a week for three hours.

A full time undergraduate load is fifteen to eighteen credit hours per semester,
with a minimum of twelve and a maximum of eighteen without Dean approval. The
MS load is nine to twelve credit hours.

The maximum load for a student on academic probation is twelve credit hours.
The maximum load for a student in the final semester, where fewer courses remain,
is set by the department.

Summer semester runs for eight weeks and a student may register for at most two
courses, normally six credit hours.

Credit hours for transferred courses are counted toward the degree requirement
but not toward the CGPA."""),
]


def main() -> None:
    written = 0
    for owner, name, body in DOCS:
        folder = config.DATA_RAW / owner
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{name}.txt"
        path.write_text(HEADER + body.strip() + "\n", encoding="utf-8")
        written += 1
    print(f"Wrote {written} placeholder documents across {len(OWNERS)} folders in {config.DATA_RAW}")


if __name__ == "__main__":
    main()
