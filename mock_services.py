import json
import os

# Load customers
CUSTOMERS = {}
with open('data/customers.json') as f:
    data = json.load(f)
    for cust in data:
        CUSTOMERS[cust['phone']] = cust

def get_kyc(phone: str):
    """Mock CRM: return customer by phone"""
    return CUSTOMERS.get(phone)

def get_credit_score(phone: str):
    """Mock Credit Bureau API"""
    cust = get_kyc(phone)
    return cust['credit_score'] if cust else 600

def get_preapproved_limit(phone: str):
    """Mock Offer Mart"""
    cust = get_kyc(phone)
    return cust.get('pre_approved_limit', 0) if cust else 0

def get_customer_salary(phone: str):
    cust = get_kyc(phone)
    return cust.get('salary', 0) if cust else 0