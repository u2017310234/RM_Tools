import numpy as np

def calculate_var_historical_simulation(returns: list, confidence_level: float, holding_period_days: int = 1) -> float:
    """
    Calculates Value at Risk (VaR) using the historical simulation method.
    Assumes returns are for a single period (e.g., daily returns).
    For multi-day VaR, it naively scales the 1-day VaR (sqrt(T) rule for i.i.d. returns).
    A more accurate multi-day VaR would involve simulating multi-day returns.

    Args:
        returns (list): A list of historical profit/loss or return values (e.g., daily returns as decimals).
                        Losses should be negative, profits positive.
        confidence_level (float): The confidence level for VaR (e.g., 0.95 for 95% VaR, 0.99 for 99% VaR).
        holding_period_days (int): The holding period in days for which VaR is calculated.
                                   This implementation uses a simple scaling for multi-day VaR.

    Returns:
        float: The calculated VaR value (represented as a positive loss amount).
               Returns float('nan') if inputs are invalid or insufficient data.
    """
    if not returns or len(returns) < 20: # Need sufficient data
        print("Error: Insufficient historical return data to calculate VaR (minimum 20 observations suggested).")
        return float('nan')
    if not (0 < confidence_level < 1):
        print("Error: Confidence level must be between 0 and 1 (exclusive).")
        return float('nan')
    if holding_period_days <= 0:
        print("Error: Holding period must be a positive integer.")
        return float('nan')

    # Sort returns in ascending order (losses to profits)
    sorted_returns = sorted(returns)
    
    # Determine the index for the VaR
    # For a 95% confidence level, we are interested in the worst 5% of outcomes.
    # So, for N returns, the index is N * (1 - confidence_level)
    index = int(np.floor(len(sorted_returns) * (1 - confidence_level)))

    if index >= len(sorted_returns): # Should not happen with valid confidence_level
        index = len(sorted_returns) - 1
    elif index < 0: # Should not happen
        index = 0
        
    # VaR is the value at that index. Since returns are sorted, this is a loss.
    # We typically report VaR as a positive number representing the loss.
    var_1_day = -sorted_returns[index]

    # Scale for holding period (simplistic sqrt(T) rule, assumes i.i.d. returns)
    # This is a common simplification but has limitations.
    var_t_day = var_1_day * np.sqrt(holding_period_days)
    
    print(f"Calculated {confidence_level*100:.0f}% VaR for {holding_period_days}-day(s) (Historical Sim): {var_t_day:.4f}")
    return var_t_day

if __name__ == "__main__":
    print("--- Calculating Value at Risk (Historical Simulation) ---")
    # Example: Daily returns for an asset
    # Positive values are gains, negative values are losses
    sample_returns_profit_loss = [
        0.01, -0.02, 0.005, -0.015, 0.02, -0.03, 0.01, 0.00, -0.025, 0.012,
        -0.01, -0.005, 0.018, -0.022, 0.008, -0.013, 0.015, -0.04, 0.025, -0.009,
        0.011, -0.019, 0.003, -0.017, 0.023, -0.035, 0.014, -0.002, -0.028, 0.016
    ] # 30 data points

    var_95_1day = calculate_var_historical_simulation(sample_returns_profit_loss, 0.95, 1)
    print(f"95% 1-day VaR: {var_95_1day:.4f} (This means there is a 5% chance of losing at least this amount in 1 day)")

    var_99_1day = calculate_var_historical_simulation(sample_returns_profit_loss, 0.99, 1)
    print(f"99% 1-day VaR: {var_99_1day:.4f}")

    var_95_10day = calculate_var_historical_simulation(sample_returns_profit_loss, 0.95, 10)
    print(f"95% 10-day VaR (sqrt(T) scaled): {var_95_10day:.4f}")

    # Example with insufficient data
    print("\n--- Testing Error Cases ---")
    short_returns = [0.01, -0.02, 0.005]
    var_short = calculate_var_historical_simulation(short_returns, 0.95)
    print(f"VaR with insufficient data: {var_short}")

    # Example with invalid confidence level
    var_invalid_conf = calculate_var_historical_simulation(sample_returns_profit_loss, 1.95)
    print(f"VaR with invalid confidence: {var_invalid_conf}")
