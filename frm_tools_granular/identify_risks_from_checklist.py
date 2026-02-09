
RISK_CHECKLISTS_DB = {
    "IT": [
        {"id": "IT001", "risk_description": "System outage due to hardware failure", "category": "Operational"},
        {"id": "IT002", "risk_description": "Data breach due to cyber attack", "category": "Security"},
        {"id": "IT003", "risk_description": "Software deployment failure", "category": "Operational"},
        {"id": "IT004", "risk_description": "Ransomware attack", "category": "Security"},
        {"id": "IT005", "risk_description": "Third-party vendor system failure", "category": "Operational"},
    ],
    "Finance": [
        {"id": "FIN001", "risk_description": "Credit default by a major counterparty", "category": "Credit"},
        {"id": "FIN002", "risk_description": "Market volatility impacting investments", "category": "Market"},
        {"id": "FIN003", "risk_description": "Errors in financial reporting", "category": "Operational"},
        {"id": "FIN004", "risk_description": "Liquidity shortage", "category": "Liquidity"},
        {"id": "FIN005", "risk_description": "Interest rate risk exposure", "category": "Market"},
    ],
    "HR": [
        {"id": "HR001", "risk_description": "Key personnel departure", "category": "Operational"},
        {"id": "HR002", "risk_description": "Inadequate succession planning", "category": "Strategic"},
        {"id": "HR003", "risk_description": "Employee fraud or misconduct", "category": "Compliance"},
        {"id": "HR004", "risk_description": "Skills gap in critical areas", "category": "Operational"},
    ],
    "Legal": [
        {"id": "LEG001", "risk_description": "Regulatory non-compliance", "category": "Compliance"},
        {"id": "LEG002", "risk_description": "Contract breach by third party", "category": "Legal"},
        {"id": "LEG003", "risk_description": "Intellectual property infringement", "category": "Legal"},
        {"id": "LEG004", "risk_description": "Litigation exposure", "category": "Legal"},
    ]
}

def identify_from_checklist(category: str, checklist_db: dict = None) -> list:
    """
    Identifies potential risks from a predefined checklist based on a category.

    Args:
        category (str): The category to fetch risks for (e.g., "IT", "Finance", "HR", "Legal").
        checklist_db (dict, optional): A database/dictionary of risk checklists.
                                       Defaults to RISK_CHECKLISTS_DB.

    Returns:
        list: A list of risk dictionaries relevant to the category, or an empty list if category not found.
    """
    if checklist_db is None:
        checklist_db = RISK_CHECKLISTS_DB
        
    if category not in checklist_db:
        print(f"Warning: Category '{category}' not found in checklist database.")
        print(f"Available categories: {', '.join(checklist_db.keys())}")
        return []
    
    identified_risks = checklist_db[category]
    print(f"✓ Identified {len(identified_risks)} risks for category '{category}' from checklist.")
    return identified_risks

if __name__ == "__main__":
    print("=== Risk Identification from Checklist Tool ===\n")
    
    # Example 1: IT Risks
    print("--- Identifying Risks from Checklist ---")
    it_risks = identify_from_checklist("IT")
    if it_risks:
        print(f"\nIdentified IT Risks ({len(it_risks)} items):")
        for risk in it_risks:
            print(f"  • ID: {risk['id']}")
            print(f"    Description: {risk['risk_description']}")
            print(f"    Category: {risk['category']}")
            print()

    # Example 2: Finance Risks
    finance_risks = identify_from_checklist("Finance")
    if finance_risks:
        print(f"Identified Finance Risks ({len(finance_risks)} items):")
        for risk in finance_risks:
            print(f"  • [{risk['id']}] {risk['risk_description']} ({risk['category']})")

    # Example 3: HR Risks
    print("\n")
    hr_risks = identify_from_checklist("HR")
    if hr_risks:
        print(f"\nIdentified HR Risks ({len(hr_risks)} items):")
        for risk in hr_risks:
            print(f"  • [{risk['id']}] {risk['risk_description']} ({risk['category']})")

    # Example 4: Unknown Category
    print("\n")
    unknown_risks = identify_from_checklist("Marketing")
    if not unknown_risks:
        print("No risks identified for 'Marketing' category as it's not in the checklist.")

    # Example 5: Custom Checklist
    print("\n--- Using Custom Checklist ---")
    custom_checklist = {
        "Supply Chain": [
            {"id": "SC001", "risk_description": "Supplier bankruptcy", "category": "Operational"},
            {"id": "SC002", "risk_description": "Logistics disruption", "category": "Operational"},
        ]
    }
    sc_risks = identify_from_checklist("Supply Chain", custom_checklist)
    if sc_risks:
        print(f"\nIdentified Supply Chain Risks ({len(sc_risks)} items):")
        for risk in sc_risks:
            print(f"  • [{risk['id']}] {risk['risk_description']}")
