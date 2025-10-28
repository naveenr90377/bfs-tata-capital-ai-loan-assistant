# master_agent.py
from agents import (
    sales_agent_discuss_terms,
    verification_agent_verify,
    underwriting_agent_evaluate,
    sanction_letter_generator
)
from mock_services import get_kyc

from crewai_advisor import get_loan_advice

class MasterAgent:
    def __init__(self):
        self.state = {
            "step": "greet",
            "phone": None,
            "requested_amount": None,
            "verified": False,
            "approved": False,
            "needs_salary_slip": False,
            "salary_slip_uploaded": False,
            "sanction_letter_url": None,
            "name": None,
            "advice_given": False
        }

    def process_message(self, user_input: str):
        current_step = self.state["step"]
        response = ""

        if current_step == "greet":
            # ONLY show CrewAI advice ONCE at start
            if not self.state["advice_given"]:
                try:
                    # Ask engaging question + explain products
                    advice = get_loan_advice(user_input)
                except:
                    advice = self._fallback_advice(user_input)
                response = f"{advice}\n\nTo check your **personalized offer**, please share your registered mobile number (e.g., +919876543210)."
                self.state["advice_given"] = True
            else:
                response = "Please share your mobile number to proceed."
            self.state["step"] = "ask_phone"

        elif current_step == "ask_phone":
            phone = user_input.strip()
            if phone.startswith("+91") and len(phone) == 13:
                self.state["phone"] = phone
                result = verification_agent_verify(phone)
                if result["verified"]:
                    self.state["verified"] = True
                    self.state["name"] = result["name"]
                    response = f"Great, {result['name']}! 💍 What’s the purpose of your loan? (e.g., wedding, medical, debt consolidation)"
                    self.state["step"] = "ask_purpose"
                else:
                    response = "❌ Number not found. Please enter a valid registered mobile number."
            else:
                response = "📱 Please enter a valid Indian mobile number (e.g., +919876543210)."

        elif current_step == "ask_purpose":
            # Store purpose (optional) and ask amount
            self.state["purpose"] = user_input
            response = f"Perfect! For **{user_input}**, we offer loans from ₹50,000 to ₹10 lakhs at just 11.5% interest.\n\nHow much would you like? (e.g., 300000)"
            self.state["step"] = "ask_amount"

        elif current_step == "ask_amount":
            try:
                amount = int(user_input.replace(",", "").strip())
                if amount <= 0:
                    raise ValueError()
                self.state["requested_amount"] = amount
                response = sales_agent_discuss_terms(amount, self.state["phone"])
                uw_result = underwriting_agent_evaluate(self.state["phone"], amount, False)
                
                if uw_result.get("needs_docs"):
                    self.state["needs_salary_slip"] = True
                    self.state["step"] = "await_salary_slip"
                    response += "\n\n📎 **Please click the 'Upload Salary Slip' button below to verify income.**"
                elif uw_result["approved"]:
                    self._approve_loan()
                    response += "\n\n🎉 **Approved!** Generating your sanction letter..."
                else:
                    response = f"❌ **Not approved.** {uw_result['reason']}"
                    self.state["step"] = "end"
            except:
                response = "🔢 Please enter a valid loan amount (e.g., 250000)."

        elif current_step == "await_salary_slip":
            if "upload" in user_input.lower():
                self.state["salary_slip_uploaded"] = True
                uw_result = underwriting_agent_evaluate(self.state["phone"], self.state["requested_amount"], True)
                if uw_result["approved"]:
                    self._approve_loan()
                    response = "✅ **Verified!** Loan approved. Generating sanction letter..."
                else:
                    response = f"❌ **Not approved.** {uw_result['reason']}"
                    self.state["step"] = "end"
            else:
                response = "📎 Please click the **'Upload Salary Slip'** button."

        else:
            response = "Let's restart. Share your mobile number."
            self.state["step"] = "ask_phone"

        return response

    def _approve_loan(self):
        # CRITICAL: ONLY generate sanction letter if ALL conditions are met AND not already generated
        if (self.state["verified"] and 
            self.state["requested_amount"] and 
            self.state["approved"] is False and  # Prevent duplicate approval
            self.state["sanction_letter_url"] is None):  # Prevent duplicate PDF
        
            letter_url = sanction_letter_generator(
                self.state["phone"],
                self.state["requested_amount"],
                self.state["name"]
            )
            self.state["approved"] = True
            self.state["sanction_letter_url"] = letter_url
            self.state["step"] = "end"

    def _fallback_advice(self, user_input: str) -> str:
        ui = user_input.lower()
        if "wedding" in ui:
            return "💍 **Wedding Loan Special!** Get ₹3-10 lakhs at 11.2% interest with flexible tenure. Zero processing fees!"
        elif "medical" in ui:
            return "🏥 **Medical Emergency Loan!** Up to ₹5 lakhs disbursed in 2 hours. No documentation for pre-approved customers!"
        elif "debt" in ui:
            return "🔄 **Debt Consolidation Loan!** Combine all loans into one low-EMI payment. Save up to ₹8,000/month!"
        else:
            return "✨ **Personal Loan for Any Need!** Lowest rates (11.5%), instant approval, zero hidden charges."

    def get_state(self):
        return self.state