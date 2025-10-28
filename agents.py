from mock_services import get_kyc, get_credit_score, get_preapproved_limit, get_customer_salary
from reportlab.pdfgen import canvas
import os

# Ensure static folder exists
os.makedirs("static/sanction_letters", exist_ok=True)

# ===== WORKER AGENTS =====

def sales_agent_discuss_terms(requested_amount: int, phone: str):
    """Discuss loan terms with customer"""
    limit = get_preapproved_limit(phone)
    if requested_amount <= limit:
        return f"Great! You're pre-approved for ₹{requested_amount:,}. Interest rate: 11.5% p.a. Tenure: 36 months. Shall we proceed?"
    elif requested_amount <= 2 * limit:
        return f"We can consider ₹{requested_amount:,}, but we'll need your salary slip for verification. Would you like to upload it?"
    else:
        return f"Sorry, ₹{requested_amount:,} exceeds our limit. Your max eligible amount is ₹{2 * limit:,}."

def verification_agent_verify(phone: str):
    """Verify KYC"""
    cust = get_kyc(phone)
    if cust:
        return {"verified": True, "name": cust["name"], "city": cust["city"]}
    return {"verified": False}

def underwriting_agent_evaluate(phone: str, requested_amount: int, salary_slip_uploaded: bool = False):
    """Underwriting logic"""
    credit_score = get_credit_score(phone)
    pre_limit = get_preapproved_limit(phone)
    salary = get_customer_salary(phone)

    # Rule 1: Credit score < 700 → reject
    if credit_score < 700:
        return {"approved": False, "reason": "Your credit score is below 700."}

    # Rule 2: ≤ pre-approved → approve
    if requested_amount <= pre_limit:
        return {"approved": True, "needs_docs": False}

    # Rule 3: ≤ 2x pre-approved → need salary slip
    if requested_amount <= 2 * pre_limit:
        if salary_slip_uploaded:
            emi = requested_amount * 0.0115 * (1 + 0.0115)**36 / ((1 + 0.0115)**36 - 1)
            if emi <= 0.5 * salary:
                return {"approved": True, "needs_docs": False}
            else:
                return {"approved": False, "reason": "EMI exceeds 50% of your salary."}
        else:
            return {"approved": None, "needs_docs": True, "reason": "Please upload salary slip."}

    # Rule 4: > 2x → reject
    return {"approved": False, "reason": "Requested amount exceeds 2x pre-approved limit."}

def sanction_letter_generator(phone: str, amount: int, name: str):
    """Generate PDF sanction letter"""
    filename = f"static/sanction_letters/{phone.replace('+', '')}_sanction.pdf"
    c = canvas.Canvas(filename)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 800, "NBFC PERSONAL LOAN SANCTION LETTER")
    c.setFont("Helvetica", 12)
    c.drawString(100, 770, f"Customer Name: {name}")
    c.drawString(100, 750, f"Loan Amount Sanctioned: ₹{amount:,}")
    c.drawString(100, 730, f"Interest Rate: 11.5% per annum")
    c.drawString(100, 710, f"Tenure: 36 months")
    c.drawString(100, 690, "Status: APPROVED")
    c.drawString(100, 650, "This is a system-generated letter. No signature required.")
    c.save()
    return f"/{filename}"