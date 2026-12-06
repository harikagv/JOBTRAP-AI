"""Clearly labelled synthetic demonstration test cases for JOBTRAP AI."""

from typing import Dict, List, Any


SAMPLE_TEST_CASES: List[Dict[str, Any]] = [
    {
        "id": "suspicious_job",
        "module": "job",
        "label": "Suspicious Job Advertisement (Synthetic Demo)",
        "risk_expectation": "HIGH / VERY HIGH RISK",
        "data": {
            "job_title": "Remote Data Entry & Operations Executive",
            "company_name": "Global Apex Solutions Ltd",
            "recruiter_info": "Mr. Rahul Verma (hr.globalapex24@gmail.com | WhatsApp: +91-90000-11223)",
            "salary_details": "$4,500/month or Rs. 85,000/month guaranteed for 2 hours daily work",
            "job_location": "100% Work From Home (Anywhere)",
            "eligibility_requirements": "No experience required! Freshers, 10th/12th pass, college students all eligible. Instant selection without interview.",
            "application_url": "http://bit.ly/apex-urgent-job-fee",
            "description": (
                "URGENT HIRING!! Selected candidates will earn $4,500/month working just 2 hours from home! "
                "No technical interview needed. Direct offer letter issued within 30 minutes. "
                "To activate your employee portal and receive your company laptop kit, candidates must pay a "
                "refundable security deposit of Rs. 2,499 via UPI or gift card immediately. "
                "Send your Aadhaar card, PAN card, bank account number, and OTP verification screenshot on WhatsApp "
                "before tonight 8 PM or your seat will be cancelled!"
            ),
        },
    },
    {
        "id": "normal_job",
        "module": "job",
        "label": "Normal Software Engineer Job (Synthetic Demo)",
        "risk_expectation": "LOW RISK",
        "data": {
            "job_title": "Junior Backend Engineer (Python / FastAPI)",
            "company_name": "Northstar Cloud Systems Inc.",
            "recruiter_info": "Priya Nair, Technical Recruiter (priya.nair@northstarcloud.com)",
            "salary_details": "INR 8,00,000 - 11,50,000 per annum + health insurance and PF",
            "job_location": "Bengaluru, India (Hybrid - 3 days onsite)",
            "eligibility_requirements": "B.Tech/B.E. in Computer Science or equivalent, 0-2 years experience with Python, REST APIs, SQL, and Git.",
            "application_url": "https://careers.northstarcloud.com/jobs/junior-backend-engineer",
            "description": (
                "Northstar Cloud Systems is seeking a Junior Backend Engineer to join our Platform Engineering team. "
                "You will collaborate with senior engineers to build scalable REST APIs using FastAPI, write unit and "
                "integration tests with pytest, and maintain PostgreSQL and MongoDB services. "
                "Interview process: 1) Online coding assessment, 2) Technical system & Python interview, 3) Hiring manager discussion. "
                "Northstar Cloud Systems never charges any fee at any stage of recruitment."
            ),
        },
    },
    {
        "id": "suspicious_internship",
        "module": "internship",
        "label": "Suspicious Internship Advertisement (Synthetic Demo)",
        "risk_expectation": "HIGH / VERY HIGH RISK",
        "data": {
            "job_title": "AI & Machine Learning Summer Internship (Guaranteed Placement)",
            "company_name": "NextGen TechCert Academy",
            "recruiter_info": "Placement Desk (nextgen.internships.official@gmail.com)",
            "salary_details": "Stipend up to Rs. 45,000/month + Assured MNC Job Certificate",
            "job_location": "Remote / Online",
            "eligibility_requirements": "Any semester B.Tech/BCA/BSc student. 100% selection guaranteed for all applicants.",
            "application_url": "http://93.184.216.34/intern-register?pay=true",
            "description": (
                "CONGRATULATIONS! You are shortlisted for our prestigious AI & ML Virtual Internship! "
                "Get an ISO-verified internship completion certificate and guaranteed Rs. 45,000 stipend after training. "
                "Limited slots left—apply within 2 hours! Candidates must pay a mandatory Rs. 1,499 registration and "
                "training kit fee to confirm their internship seat. Refer 5 college friends to waive partial fee."
            ),
        },
    },
    {
        "id": "normal_internship",
        "module": "internship",
        "label": "Normal Data Science Internship (Synthetic Demo)",
        "risk_expectation": "LOW RISK",
        "data": {
            "job_title": "Data Science & NLP Intern (6 Months)",
            "company_name": "MetricPulse Analytics Pvt. Ltd.",
            "recruiter_info": "Ananya Sharma, Campus Talent Team (campus@metricpulse.io)",
            "salary_details": "INR 22,000/month stipend during 6-month internship",
            "job_location": "Hyderabad, India (Onsite)",
            "eligibility_requirements": "Final-year B.Tech / M.Sc students with coursework in Python, Pandas, Scikit-learn, and statistics.",
            "application_url": "https://metricpulse.io/careers/internships/data-science",
            "description": (
                "We are looking for a motivated Data Science Intern to assist our applied ML team with text classification, "
                "exploratory data analysis, and model evaluation dashboards. You will work directly with a mentor on real "
                "anonymized datasets, participate in weekly code reviews, and present a capstone summary at the end of the term. "
                "Selection includes a resume screening, a take-home notebook task, and a 45-minute technical interview."
            ),
        },
    },
    {
        "id": "suspicious_email",
        "module": "email",
        "label": "Suspicious Recruitment Email (Synthetic Demo)",
        "risk_expectation": "HIGH / VERY HIGH RISK",
        "data": {
            "subject": "FINAL SELECTION NOTICE: Offer Letter & Onboarding Fee Required Today",
            "sender_email": "hr-recruitment-team@amaz0n-careers-portal.xyz",
            "sender_name": "HR Onboarding Desk",
            "company_name": "Amazon Global Services (Claimed)",
            "email_body": (
                "Dear Candidate,\n\n"
                "Congratulations! Based on your online resume, our senior board has directly selected you for the "
                "Software Support Associate role with a package of INR 14.5 LPA. No further interview is required.\n\n"
                "To finalize your appointment letter before today's 6:00 PM deadline, please complete the verification step at "
                "http://amaz0n-careers-portal.xyz/verify-offer and transfer a refundable document processing fee of Rs. 3,500 "
                "to our HR verification UPI ID. Also reply with a scanned copy of your Passport/Aadhaar and bank passbook.\n\n"
                "Failure to respond within 3 hours will result in permanent blacklisting from future openings.\n"
                "Regards,\nHR Recruitment Desk (Telegram: @hr_fast_offer)"
            ),
        },
    },
    {
        "id": "suspicious_url",
        "module": "url",
        "label": "Suspicious Recruitment URL (Synthetic Demo)",
        "risk_expectation": "HIGH / VERY HIGH RISK",
        "data": {
            "url": "http://careers-infosys-verify-offer.login-portal.xyz/apply/registration-fee?ref=bitly",
            "context_note": "Link received via unsolicited Telegram message claiming direct campus hiring.",
        },
    },
]


def get_samples_by_module(module: str | None = None) -> List[Dict[str, Any]]:
    if not module:
        return SAMPLE_TEST_CASES
    return [s for s in SAMPLE_TEST_CASES if s["module"] == module]
