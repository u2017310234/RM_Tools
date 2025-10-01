\
def select_risk_treatment_strategy(risk_id: str, risk_level: str, available_options: list, budget_constraint: float = float('inf')) -> dict:
    """
    Selects an appropriate risk treatment strategy based on risk level, options, and budget.

    Args:
        risk_id (str): Unique identifier for the risk.
        risk_level (str): The assessed level of the risk (e.g., "Low", "Medium", "High", "Critical").
        available_options (list): A list of dicts, where each dict is a treatment option with "name" and "cost".
                                  Example: [{"name": "Mitigate", "cost": 5000}, {"name": "Transfer", "cost": 7000}]
        budget_constraint (float, optional): Maximum budget available for treatment. Defaults to infinity.

    Returns:
        dict: A dictionary with the risk_id and the selected_strategy (name and cost) or a decision to accept/monitor.
    """
    decision = {
        "risk_id": risk_id,
        "risk_level": risk_level,
        "selected_strategy": "Accept (Monitor)",
        "estimated_cost": 0
    }

    # Sort options by cost to prefer cheaper effective options
    sorted_options = sorted([opt for opt in available_options if opt.get("cost", float('inf')) <= budget_constraint], key=lambda x: x.get("cost", float('inf')))

    print(f"Selecting treatment for {risk_id} (Level: {risk_level}, Budget: {budget_constraint}) from options: {available_options}")

    if risk_level == "Critical":
        # For critical risks, try to find any affordable mitigation or transfer
        for option in sorted_options:
            if option["name"] in ["Mitigate", "Avoid", "Transfer"]:
                decision["selected_strategy"] = option["name"]
                decision["estimated_cost"] = option.get("cost", 0)
                return decision
        decision["selected_strategy"] = "Accept (High Priority Monitoring & Contingency Planning)" # If no affordable primary option
    elif risk_level == "High":
        for option in sorted_options:
            if option["name"] in ["Mitigate", "Transfer"]:
                decision["selected_strategy"] = option["name"]
                decision["estimated_cost"] = option.get("cost", 0)
                return decision
    elif risk_level == "Medium":
        for option in sorted_options:
            if option["name"] == "Mitigate" and option.get("cost", float('inf')) < budget_constraint / 2 : # Example: only mitigate if relatively cheap
                decision["selected_strategy"] = option["name"]
                decision["estimated_cost"] = option.get("cost", 0)
                return decision
        decision["selected_strategy"] = "Accept (Regular Monitoring)"
    else: # Low risk
        decision["selected_strategy"] = "Accept (Standard Monitoring)"
        
    return decision

if __name__ == "__main__":
    # Example Usage
    options = [
        {"name": "Avoid", "cost": 10000},
        {"name": "Mitigate", "cost": 5000},
        {"name": "Transfer", "cost": 7000, "details": "Insurance"},
        {"name": "Accept", "cost": 0}
    ]

    treatment1 = select_risk_treatment_strategy("R001_CriticalRisk", "Critical", options, budget_constraint=8000)
    print("\\nTreatment for R001_CriticalRisk:")
    for key, value in treatment1.items():
        print(f"- {key.replace('_', ' ').title()}: {value}")

    treatment2 = select_risk_treatment_strategy("R002_HighRisk", "High", options, budget_constraint=6000)
    print("\\nTreatment for R002_HighRisk:")
    for key, value in treatment2.items():
        print(f"- {key.replace('_', ' ').title()}: {value}")
        
    treatment3 = select_risk_treatment_strategy("R003_MediumRisk", "Medium", options, budget_constraint=2000)
    print("\\nTreatment for R003_MediumRisk:")
    for key, value in treatment3.items():
        print(f"- {key.replace('_', ' ').title()}: {value}")

    treatment4 = select_risk_treatment_strategy("R004_LowRisk", "Low", options)
    print("\\nTreatment for R004_LowRisk:")
    for key, value in treatment4.items():
        print(f"- {key.replace('_', ' ').title()}: {value}")
