\
# Placeholder for risk policies storage. In a real system, this would be a database or a document management system.
RISK_POLICIES_DATABASE = {
    "credit_risk_v1.2": {
        "title": "Credit Risk Management Policy",
        "version": "1.2",
        "effective_date": "2024-01-01",
        "scope": "All lending and credit-extending activities.",
        "key_clauses": [
            "Clause 1: Creditworthiness assessment standards.",
            "Clause 2: Exposure limits and concentration risk.",
            "Clause 3: Reporting and monitoring requirements."
        ],
        "owner": "Chief Risk Officer"
    },
    "operational_risk_v2.0": {
        "title": "Operational Risk Framework",
        "version": "2.0",
        "effective_date": "2023-06-15",
        "scope": "All business units and operational processes.",
        "key_clauses": [
            "Clause A: Risk and Control Self-Assessment (RCSA) process.",
            "Clause B: Incident management and reporting.",
            "Clause C: Business continuity and disaster recovery planning."
        ],
        "owner": "Head of Operations"
    }
}

def get_risk_policy_details(policy_id: str) -> dict:
    """
    Retrieves details for a specific risk policy.

    Args:
        policy_id (str): The unique identifier of the policy (e.g., "credit_risk_v1.2").

    Returns:
        dict: A dictionary containing the policy details if found, otherwise an error message.
    """
    print(f"Fetching details for policy ID: {policy_id}")
    if policy_id in RISK_POLICIES_DATABASE:
        return RISK_POLICIES_DATABASE[policy_id]
    else:
        return {"error": f"Policy with ID '{policy_id}' not found."}

def list_available_policies() -> list:
    """
    Lists all available risk policy IDs and titles.

    Returns:
        list: A list of dictionaries, each with "id" and "title" of a policy.
    """
    print("Listing all available policies.")
    return [{"id": pid, "title": data.get("title", "N/A")} for pid, data in RISK_POLICIES_DATABASE.items()]

if __name__ == "__main__":
    # Example Usage
    policy_id_to_fetch = "credit_risk_v1.2"
    details = get_risk_policy_details(policy_id_to_fetch)
    print(f"\\nDetails for Policy '{policy_id_to_fetch}':")
    if "error" in details:
        print(details["error"])
    else:
        for key, value in details.items():
            print(f"- {key.replace('_', ' ').title()}: {value}")

    unknown_policy_id = "market_risk_v1.0"
    details_unknown = get_risk_policy_details(unknown_policy_id)
    print(f"\\nDetails for Policy '{unknown_policy_id}':")
    if "error" in details_unknown:
        print(details_unknown["error"])
    else:
        # This part should not be reached for unknown_policy_id
        for key, value in details_unknown.items():
            print(f"- {key.replace('_', ' ').title()}: {value}")
            
    print("\\nAvailable Policies:")
    available = list_available_policies()
    for policy_info in available:
        print(f"- ID: {policy_info['id']}, Title: {policy_info['title']}")
