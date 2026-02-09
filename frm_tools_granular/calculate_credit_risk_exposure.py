import numpy as np

def calculate_credit_exposure(
    principal: float,
    probability_of_default: float,
    loss_given_default: float,
    exposure_at_default: float = None
) -> dict:
    """
    Calculates expected loss and related credit risk metrics for a credit exposure.

    Expected Loss (EL) = PD × LGD × EAD
    
    Where:
    - PD = Probability of Default
    - LGD = Loss Given Default (as a percentage, e.g., 0.5 for 50%)
    - EAD = Exposure at Default (defaults to principal if not provided)

    Args:
        principal (float): The principal amount of the exposure.
        probability_of_default (float): PD, between 0 and 1.
        loss_given_default (float): LGD, between 0 and 1 (e.g., 0.4 for 40% loss).
        exposure_at_default (float, optional): EAD. Defaults to principal.

    Returns:
        dict: A dictionary containing expected loss and related metrics.
              Returns error dict if inputs are invalid.
    """
    if principal <= 0:
        print("Error: Principal must be positive.")
        return {"error": "Invalid principal"}
    
    if not (0 <= probability_of_default <= 1):
        print("Error: Probability of default must be between 0 and 1.")
        return {"error": "Invalid PD"}
    
    if not (0 <= loss_given_default <= 1):
        print("Error: Loss given default must be between 0 and 1.")
        return {"error": "Invalid LGD"}
    
    # Default EAD to principal if not provided
    if exposure_at_default is None:
        exposure_at_default = principal
    elif exposure_at_default < 0:
        print("Error: Exposure at default cannot be negative.")
        return {"error": "Invalid EAD"}
    
    # Calculate Expected Loss
    expected_loss = probability_of_default * loss_given_default * exposure_at_default
    
    # Calculate Unexpected Loss (simplified using standard deviation approximation)
    # UL ≈ EAD × √(PD × (1-PD)) × LGD (simplified formula)
    unexpected_loss = exposure_at_default * np.sqrt(probability_of_default * (1 - probability_of_default)) * loss_given_default
    
    # Recovery rate
    recovery_rate = 1 - loss_given_default
    
    # Expected recovery
    expected_recovery = probability_of_default * recovery_rate * exposure_at_default
    
    result = {
        "expected_loss": expected_loss,
        "unexpected_loss": unexpected_loss,
        "expected_loss_percentage": (expected_loss / principal) * 100,
        "principal": principal,
        "probability_of_default": probability_of_default,
        "loss_given_default": loss_given_default,
        "recovery_rate": recovery_rate,
        "exposure_at_default": exposure_at_default,
        "expected_recovery": expected_recovery,
        "worst_case_loss": loss_given_default * exposure_at_default
    }
    
    print(f"✓ Expected Loss: ${expected_loss:,.2f}")
    print(f"  Expected Loss %: {result['expected_loss_percentage']:.4f}%")
    print(f"  Unexpected Loss: ${unexpected_loss:,.2f}")
    print(f"  Expected Recovery: ${expected_recovery:,.2f}")
    
    return result

if __name__ == "__main__":
    print("=== Credit Risk Exposure Calculation Tool ===\n")
    
    # Example 1: Corporate loan
    print("--- Example 1: Corporate Loan ---")
    result1 = calculate_credit_exposure(
        principal=1_000_000,
        probability_of_default=0.02,  # 2% PD
        loss_given_default=0.45       # 45% LGD (55% recovery)
    )
    if "error" not in result1:
        print(f"\nLoan Details:")
        print(f"  Principal: ${result1['principal']:,.2f}")
        print(f"  PD: {result1['probability_of_default']*100:.2f}%")
        print(f"  LGD: {result1['loss_given_default']*100:.2f}%")
        print(f"  Recovery Rate: {result1['recovery_rate']*100:.2f}%")
        print(f"\nRisk Metrics:")
        print(f"  Expected Loss: ${result1['expected_loss']:,.2f}")
        print(f"  Unexpected Loss: ${result1['unexpected_loss']:,.2f}")
        print(f"  Worst Case Loss: ${result1['worst_case_loss']:,.2f}")
    
    # Example 2: High-risk exposure
    print("\n\n--- Example 2: High-Risk Exposure ---")
    result2 = calculate_credit_exposure(
        principal=500_000,
        probability_of_default=0.15,  # 15% PD - high risk
        loss_given_default=0.70       # 70% LGD - low recovery
    )
    if "error" not in result2:
        print(f"\nComparison with Example 1:")
        print(f"  Example 1 EL%: {result1['expected_loss_percentage']:.4f}%")
        print(f"  Example 2 EL%: {result2['expected_loss_percentage']:.4f}%")
        print(f"  → Higher PD and LGD result in significantly higher expected loss percentage")
    
    # Example 3: Revolving credit line (EAD < Principal)
    print("\n\n--- Example 3: Revolving Credit Line ---")
    result3 = calculate_credit_exposure(
        principal=2_000_000,
        probability_of_default=0.05,
        loss_given_default=0.40,
        exposure_at_default=1_200_000  # Customer has only drawn 60% of line
    )
    if "error" not in result3:
        print(f"\nCredit Line Details:")
        print(f"  Total Credit Line: ${result3['principal']:,.2f}")
        print(f"  Current Exposure (EAD): ${result3['exposure_at_default']:,.2f}")
        print(f"  Utilization: {(result3['exposure_at_default']/result3['principal'])*100:.1f}%")
    
    # Example 4: Portfolio of exposures
    print("\n\n--- Example 4: Portfolio of Credit Exposures ---")
    exposures = [
        {"name": "Loan A", "principal": 1_000_000, "pd": 0.02, "lgd": 0.45},
        {"name": "Loan B", "principal": 750_000, "pd": 0.05, "lgd": 0.50},
        {"name": "Loan C", "principal": 1_500_000, "pd": 0.01, "lgd": 0.30},
        {"name": "Loan D", "principal": 500_000, "pd": 0.10, "lgd": 0.60},
    ]
    
    total_principal = 0
    total_expected_loss = 0
    
    print("\nPortfolio Expected Loss Calculation:")
    print(f"{'Loan':<10} {'Principal':>15} {'PD':>8} {'LGD':>8} {'Expected Loss':>18}")
    print("-" * 65)
    
    for exp in exposures:
        result = calculate_credit_exposure(exp['principal'], exp['pd'], exp['lgd'])
        if "error" not in result:
            total_principal += exp['principal']
            total_expected_loss += result['expected_loss']
            print(f"{exp['name']:<10} ${exp['principal']:>13,.0f} {exp['pd']*100:>6.1f}% {exp['lgd']*100:>6.1f}% ${result['expected_loss']:>16,.2f}")
    
    print("-" * 65)
    print(f"{'Total':<10} ${total_principal:>13,.0f} {'':>8} {'':>8} ${total_expected_loss:>16,.2f}")
    print(f"\nPortfolio Expected Loss Rate: {(total_expected_loss/total_principal)*100:.4f}%")
    
    # Error cases
    print("\n\n--- Testing Error Cases ---")
    result_error1 = calculate_credit_exposure(-1000, 0.02, 0.45)  # Negative principal
    result_error2 = calculate_credit_exposure(1000, 1.5, 0.45)    # Invalid PD
    result_error3 = calculate_credit_exposure(1000, 0.02, -0.1)   # Invalid LGD
