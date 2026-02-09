import numpy as np

def calculate_sharpe_ratio(returns: list, risk_free_rate: float = 0.0, annualization_factor: int = 252) -> dict:
    """
    Calculates the Sharpe Ratio, a measure of risk-adjusted return.
    
    Sharpe Ratio = (Mean Return - Risk-Free Rate) / Standard Deviation of Returns

    Args:
        returns (list): A list of periodic returns (e.g., daily returns as decimals).
        risk_free_rate (float): The risk-free rate for the period (annualized).
                                Defaults to 0.0.
        annualization_factor (int): Factor to annualize returns and volatility.
                                    252 for daily, 52 for weekly, 12 for monthly.
                                    Defaults to 252 (daily).

    Returns:
        dict: A dictionary containing the Sharpe ratio and related statistics.
              Returns error dict if inputs are invalid.
    """
    if not returns or len(returns) < 2:
        print("Error: Need at least 2 return observations to calculate Sharpe ratio.")
        return {"error": "Insufficient data"}
    
    # Convert to numpy array
    returns_array = np.array(returns)
    
    # Calculate statistics
    mean_return = np.mean(returns_array)
    std_return = np.std(returns_array, ddof=1)
    
    if std_return == 0:
        print("Warning: Standard deviation is zero, Sharpe ratio is undefined.")
        return {"error": "Zero volatility"}
    
    # Annualize the returns and volatility
    annualized_return = mean_return * annualization_factor
    annualized_volatility = std_return * np.sqrt(annualization_factor)
    
    # Adjust risk-free rate to the period if it's provided as annualized
    period_risk_free_rate = risk_free_rate / annualization_factor
    
    # Calculate Sharpe ratio
    sharpe_ratio = (mean_return - period_risk_free_rate) / std_return
    
    # Annualized Sharpe ratio
    annualized_sharpe = sharpe_ratio * np.sqrt(annualization_factor)
    
    result = {
        "sharpe_ratio": sharpe_ratio,
        "annualized_sharpe_ratio": annualized_sharpe,
        "mean_return": mean_return,
        "annualized_return": annualized_return,
        "volatility": std_return,
        "annualized_volatility": annualized_volatility,
        "risk_free_rate": risk_free_rate,
        "observations": len(returns),
        "annualization_factor": annualization_factor
    }
    
    print(f"✓ Calculated Sharpe Ratio: {sharpe_ratio:.4f}")
    print(f"  Annualized Sharpe Ratio: {annualized_sharpe:.4f}")
    print(f"  Annualized Return: {annualized_return*100:.2f}%")
    print(f"  Annualized Volatility: {annualized_volatility*100:.2f}%")
    
    return result

if __name__ == "__main__":
    print("=== Sharpe Ratio Calculation Tool ===\n")
    
    # Example 1: Strong performer
    print("--- Example 1: Strong Performer ---")
    strong_returns = [0.015, 0.012, -0.005, 0.018, 0.010, 0.022, -0.008, 0.014, 0.016, 0.011,
                      0.013, 0.009, 0.020, -0.003, 0.017, 0.012, 0.015, 0.008, 0.019, 0.014]
    
    result1 = calculate_sharpe_ratio(strong_returns, risk_free_rate=0.02)
    if "error" not in result1:
        print(f"\nInterpretation:")
        sharpe = result1['annualized_sharpe_ratio']
        if sharpe > 2:
            print(f"  Excellent risk-adjusted performance (Sharpe > 2)")
        elif sharpe > 1:
            print(f"  Good risk-adjusted performance (Sharpe > 1)")
        elif sharpe > 0:
            print(f"  Positive risk-adjusted return")
        else:
            print(f"  Poor risk-adjusted performance (Sharpe < 0)")
    
    # Example 2: Moderate performer with higher volatility
    print("\n\n--- Example 2: Moderate Performer (Higher Volatility) ---")
    moderate_returns = [0.025, -0.020, 0.030, -0.015, 0.028, -0.022, 0.035, -0.018, 0.020, -0.012,
                        0.032, -0.025, 0.027, -0.010, 0.024, -0.015, 0.030, -0.020, 0.026, -0.013]
    
    result2 = calculate_sharpe_ratio(moderate_returns, risk_free_rate=0.02)
    if "error" not in result2:
        print(f"\nComparison with Example 1:")
        print(f"  Example 1 Sharpe: {result1.get('annualized_sharpe_ratio', 0):.4f}")
        print(f"  Example 2 Sharpe: {result2['annualized_sharpe_ratio']:.4f}")
        print(f"  → Higher volatility results in lower Sharpe ratio despite similar returns")
    
    # Example 3: Poor performer
    print("\n\n--- Example 3: Poor Performer ---")
    poor_returns = [-0.008, -0.012, 0.005, -0.015, -0.010, 0.003, -0.018, 0.008, -0.012, -0.005,
                    -0.010, 0.002, -0.014, 0.006, -0.009, -0.011, 0.004, -0.013, -0.007, -0.015]
    
    result3 = calculate_sharpe_ratio(poor_returns, risk_free_rate=0.02)
    if "error" not in result3:
        print(f"\nInterpretation:")
        if result3['annualized_sharpe_ratio'] < 0:
            print(f"  Negative Sharpe ratio → Underperforming risk-free rate")
            print(f"  Better to invest in risk-free asset")
    
    # Example 4: Different time periods
    print("\n\n--- Example 4: Monthly Returns (Different Annualization) ---")
    monthly_returns = [0.02, -0.01, 0.03, 0.01, 0.025, -0.015, 0.02, 0.018, -0.008, 0.022, 0.015, 0.012]
    
    result4 = calculate_sharpe_ratio(monthly_returns, risk_free_rate=0.02, annualization_factor=12)
    if "error" not in result4:
        print(f"  Using monthly data with annualization factor of 12")
    
    # Error cases
    print("\n\n--- Testing Error Cases ---")
    result_error = calculate_sharpe_ratio([0.01])
    
    # Zero volatility case
    zero_vol_returns = [0.01] * 20
    result_zero_vol = calculate_sharpe_ratio(zero_vol_returns)
