\
def assess_risk_level(risk_id: str, likelihood: float, impact_severity: float) -> dict:
    """
    Assesses the level of a given risk based on its likelihood and impact.

    Args:
        risk_id (str): Unique identifier for the risk.
        likelihood (float): Probability of the risk occurring (0.0 to 1.0).
        impact_severity (float): Severity of the risk's impact if it occurs (0.0 to 1.0, 
                                 where 1.0 is highest impact).

    Returns:
        dict: A dictionary containing the risk_id, likelihood, impact, and a calculated risk_score
              and qualitative risk_level (e.g., "Low", "Medium", "High", "Critical").
    """
    if not (0.0 <= likelihood <= 1.0 and 0.0 <= impact_severity <= 1.0):
        raise ValueError("Likelihood and impact must be between 0.0 and 1.0.")

    risk_score = likelihood * impact_severity # Simple multiplicative model

    qualitative_level = "Low"
    if risk_score >= 0.7:
        qualitative_level = "Critical"
    elif risk_score >= 0.4:
        qualitative_level = "High"
    elif risk_score >= 0.15:
        qualitative_level = "Medium"
        
    assessment_result = {
        "risk_id": risk_id,
        "likelihood": likelihood,
        "impact_severity": impact_severity,
        "calculated_risk_score": round(risk_score, 3),
        "qualitative_risk_level": qualitative_level
    }
    print(f"Assessing risk: {risk_id}, Likelihood: {likelihood}, Impact: {impact_severity}")
    return assessment_result

if __name__ == "__main__":
    # Example Usage
    risk1_assessment = assess_risk_level(risk_id="R001_MarketVolatility", likelihood=0.6, impact_severity=0.8)
    print("\\nRisk Assessment for R001:")
    for key, value in risk1_assessment.items():
        print(f"- {key.replace('_', ' ').title()}: {value}")

    risk2_assessment = assess_risk_level(risk_id="R002_OperationalFailure", likelihood=0.2, impact_severity=0.5)
    print("\\nRisk Assessment for R002:")
    for key, value in risk2_assessment.items():
        print(f"- {key.replace('_', ' ').title()}: {value}")

    try:
        assess_risk_level("R003_InvalidInput", 1.5, 0.5)
    except ValueError as e:
        print(f"\\nError in assessment: {e}")
