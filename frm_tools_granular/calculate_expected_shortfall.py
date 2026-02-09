import numpy as np

def calculate_expected_shortfall(returns: list, confidence_level: float, holding_period_days: int = 1) -> float:
    """
    Calculates Expected Shortfall (ES), also known as Conditional Value at Risk (CVaR).
    ES represents the average loss in the worst cases beyond the VaR threshold.

    Args:
        returns (list): A list of historical profit/loss or return values (e.g., daily returns as decimals).
                        Losses should be negative, profits positive.
        confidence_level (float): The confidence level for ES (e.g., 0.95 for 95% ES, 0.99 for 99% ES).
        holding_period_days (int): The holding period in days for which ES is calculated.

    Returns:
        float: The calculated Expected Shortfall value (represented as a positive loss amount).
               Returns float('nan') if inputs are invalid or insufficient data.
    """
    if not returns or len(returns) < 20:
        print("Error: Insufficient historical return data to calculate ES (minimum 20 observations suggested).")
        return float('nan')
    if not (0 < confidence_level < 1):
        print("Error: Confidence level must be between 0 and 1 (exclusive).")
        return float('nan')
    if holding_period_days <= 0:
        print("Error: Holding period must be a positive integer.")
        return float('nan')

    # Sort returns in ascending order (losses to profits)
    sorted_returns = sorted(returns)
    
    # Determine the VaR threshold index
    var_index = int(np.floor(len(sorted_returns) * (1 - confidence_level)))
    if var_index >= len(sorted_returns):
        var_index = len(sorted_returns) - 1
    elif var_index < 0:
        var_index = 0
    
    # Expected Shortfall is the average of all losses beyond VaR
    # (all returns from index 0 to var_index)
    worst_returns = sorted_returns[:var_index + 1]
    
    if not worst_returns:
        print("Warning: No returns in the tail for ES calculation.")
        return float('nan')
    
    # Calculate average of the worst returns
    es_1_day = -np.mean(worst_returns)
    
    # Scale for holding period (sqrt(T) rule)
    es_t_day = es_1_day * np.sqrt(holding_period_days)
    
    print(f"✓ Calculated {confidence_level*100:.0f}% Expected Shortfall for {holding_period_days}-day(s): {es_t_day:.4f}")
    print(f"  (Average of worst {len(worst_returns)} returns out of {len(returns)} total)")
    return es_t_day

if __name__ == "__main__":
    print("=== Expected Shortfall (CVaR) Calculation Tool ===\n")
    
    # Example: Daily returns for an asset
    sample_returns = [
        0.01, -0.02, 0.005, -0.015, 0.02, -0.03, 0.01, 0.00, -0.025, 0.012,
        -0.01, -0.005, 0.018, -0.022, 0.008, -0.013, 0.015, -0.04, 0.025, -0.009,
        0.011, -0.019, 0.003, -0.017, 0.023, -0.035, 0.014, -0.002, -0.028, 0.016
    ]
    
    print("--- Calculating Expected Shortfall ---")
    es_95_1day = calculate_expected_shortfall(sample_returns, 0.95, 1)
    print(f"95% 1-day ES: {es_95_1day:.4f}")
    print("  (This is the average loss in the worst 5% of cases)\n")

    es_99_1day = calculate_expected_shortfall(sample_returns, 0.99, 1)
    print(f"99% 1-day ES: {es_99_1day:.4f}\n")

    es_95_10day = calculate_expected_shortfall(sample_returns, 0.95, 10)
    print(f"95% 10-day ES (sqrt(T) scaled): {es_95_10day:.4f}\n")
    
    # Comparison with VaR
    print("--- Comparison: ES vs VaR ---")
    sorted_returns = sorted(sample_returns)
    var_index_95 = int(np.floor(len(sorted_returns) * 0.05))
    var_95 = -sorted_returns[var_index_95]
    print(f"95% 1-day VaR: {var_95:.4f}")
    print(f"95% 1-day ES:  {es_95_1day:.4f}")
    print(f"ES/VaR Ratio:  {es_95_1day/var_95:.2f} (ES is typically higher than VaR)")
    
    # Error cases
    print("\n--- Testing Error Cases ---")
    es_short = calculate_expected_shortfall([0.01, -0.02], 0.95)
    print(f"ES with insufficient data: {es_short}")
