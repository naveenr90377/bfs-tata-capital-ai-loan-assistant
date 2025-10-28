# crewai_advisor.py
"""
Real-time CrewAI-powered loan advisor using Ollama's Llama3.
No internet or API key required — runs 100% offline.
"""

from crewai import Agent, Task, Crew
from langchain_community.llms import Ollama

# Initialize Llama3 via Ollama (must have Ollama installed and running)
try:
    llm = Ollama(model="llama3", temperature=0.7)
except Exception as e:
    llm = None
    print("⚠️ Ollama not available. Using fallback advice.")

def get_loan_advice(user_input: str) -> str:
    """
    Generates smart, engaging loan advice using real CrewAI agents.
    If Ollama is unavailable, falls back to rule-based advice.
    """
    if llm is None:
        return _fallback_advice(user_input)

    try:
        # Define specialized agents
        loan_specialist = Agent(
            role="Personal Loan Specialist",
            goal="Understand the customer's loan purpose and suggest ideal loan products from our NBFC",
            backstory=(
                "You are an expert at a top Indian NBFC. You know all loan products: "
                "Wedding Loan (₹3-10L, 11.2%), Medical Loan (up to ₹5L, instant disbursement), "
                "Debt Consolidation Loan (save up to ₹8,000/month), Home Improvement Loan (₹2-7L). "
                "You always ask engaging questions and explain benefits clearly."
            ),
            llm=llm,
            verbose=False,
            allow_delegation=False
        )

        product_advisor = Agent(
            role="Financial Product Advisor",
            goal="Explain NBFC loan products in a friendly, persuasive way",
            backstory=(
                "You help customers understand how our loans solve their problems. "
                "You highlight key benefits: low rates, fast approval, zero hidden charges. "
                "You NEVER mention competitors."
            ),
            llm=llm,
            verbose=False,
            allow_delegation=False
        )

        # Create tasks
        task1 = Task(
            description=(
                f"Customer says: '{user_input}'. "
                "First, ask an engaging follow-up question about their loan purpose. "
                "Then, suggest 1-2 relevant NBFC loan products with key details (amount range, interest rate, unique benefit)."
            ),
            expected_output=(
                "A friendly, engaging message that:\n"
                "1. Asks a follow-up question about loan purpose\n"
                "2. Recommends 1-2 loan products with amounts, rates, and benefits\n"
                "3. Uses emojis and enthusiastic tone\n"
                "4. Keeps it under 3 lines"
            ),
            agent=loan_specialist
        )

        task2 = Task(
            description="Refine the message to be more persuasive and customer-friendly. Add 1-2 relevant emojis.",
            expected_output="A polished, engaging loan advisory message under 3 lines.",
            agent=product_advisor
        )

        # Execute crew
        crew = Crew(
            agents=[loan_specialist, product_advisor],
            tasks=[task1, task2],
            verbose=False
        )

        result = crew.kickoff()
        return str(result).strip()

    except Exception as e:
        print(f"⚠️ CrewAI failed: {e}")
        return _fallback_advice(user_input)

def _fallback_advice(user_input: str) -> str:
    """Rule-based fallback if CrewAI fails"""
    ui = user_input.lower()
    if any(word in ui for word in ["wedding", "marriage", "baraat", "engagement"]):
        return "💍 **Wedding Loan Special!**\nGet ₹3-10 lakhs at just 11.2% interest with flexible tenure. Zero processing fees!"
    elif any(word in ui for word in ["medical", "hospital", "surgery", "treatment", "emergency"]):
        return "🏥 **Medical Emergency Loan!**\nUp to ₹5 lakhs disbursed in 2 hours. No documentation for pre-approved customers!"
    elif any(word in ui for word in ["debt", "credit card", "consolidate", "multiple loans", "emi"]):
        return "🔄 **Debt Consolidation Loan!**\nCombine all loans into one low-EMI payment. Save up to ₹8,000/month!"
    elif any(word in ui for word in ["home", "renovation", "interior", "furniture", "repair"]):
        return "🏠 **Home Improvement Loan!**\n₹2-7 lakhs disbursed in 24 hours. No collateral needed!"
    elif any(word in ui for word in ["travel", "vacation", "abroad", "trip", "holiday"]):
        return "✈️ **Travel Loan!**\nFund your dream vacation with instant personal loan up to ₹4 lakhs!"
    else:
        return "✨ **Personal Loan for Any Need!**\nLowest rates (11.5%), instant approval, zero hidden charges. What's your loan purpose?"

# Test the function (uncomment to test)
# if __name__ == "__main__":
#     print(get_loan_advice("I need a loan for my sister's wedding"))