
def calculate_risk_score(likelihood: float, impact: float, method: str = "multiply") -> float:
    """
    Calculates a risk score based on likelihood and impact.

    Args:
        likelihood (float): A numerical value representing the likelihood of the risk (e.g., 1-5 scale).
        impact (float): A numerical value representing the impact of the risk (e.g., 1-5 scale).
        method (str, optional): The method to calculate the score. 
                                Currently supports "multiply" or "add". Defaults to "multiply".

    Returns:
        float: The calculated risk score. Returns -1.0 if method is invalid or inputs are non-positive.
    """
    if likelihood <= 0 or impact <= 0:
        print("Error: Likelihood and impact must be positive values.")
        return -1.0

    if method == "multiply":
        score = likelihood * impact
    elif method == "add":
        score = likelihood + impact
    else:
        print(f"Error: Unknown risk scoring method '{method}'. Supported methods are 'multiply', 'add'.")
        return -1.0
        
    print(f"✓ Calculated risk score: {score:.2f} (Likelihood: {likelihood}, Impact: {impact}, Method: {method})")
    return score

if __name__ == "__main__":
    print("=== Risk Score Calculation Tool ===\n")
    
    print("--- Calculating Risk Score (Multiplicative Method) ---")
    score1 = calculate_risk_score(likelihood=3, impact=4, method="multiply")
    print(f"Score 1 (3 × 4): {score1}\n")

    score2 = calculate_risk_score(likelihood=5, impact=5) # Default multiply
    print(f"Score 2 (5 × 5, default method): {score2}\n")

    print("--- Calculating Risk Score (Additive Method) ---")
    score3 = calculate_risk_score(likelihood=2, impact=3, method="add")
    print(f"Score 3 (2 + 3): {score3}\n")
    
    print("--- Testing Error Cases ---")
    score_invalid_method = calculate_risk_score(likelihood=2, impact=3, method="divide")
    print(f"Score with invalid method: {score_invalid_method}\n")

    score_invalid_input = calculate_risk_score(likelihood=0, impact=3)
    print(f"Score with invalid input (likelihood=0): {score_invalid_input}\n")
    
    score_negative = calculate_risk_score(likelihood=-2, impact=3)
    print(f"Score with negative input: {score_negative}\n")
    
    print("--- Practical Examples ---")
    print("\nExample 1: Low Risk")
    low_risk_score = calculate_risk_score(likelihood=1, impact=2)
    print(f"Risk Score: {low_risk_score}")
    
    print("\nExample 2: Medium Risk")
    medium_risk_score = calculate_risk_score(likelihood=3, impact=3)
    print(f"Risk Score: {medium_risk_score}")
    
    print("\nExample 3: High Risk")
    high_risk_score = calculate_risk_score(likelihood=4, impact=5)
    print(f"Risk Score: {high_risk_score}")
    
    print("\nExample 4: Critical Risk")
    critical_risk_score = calculate_risk_score(likelihood=5, impact=5)
    print(f"Risk Score: {critical_risk_score}")
