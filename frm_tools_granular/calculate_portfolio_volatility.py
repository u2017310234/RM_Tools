import numpy as np

def calculate_portfolio_volatility(weights: list, returns_matrix: list, return_correlation: bool = True) -> dict:
    """
    Calculates portfolio volatility (standard deviation) given asset weights and historical returns.

    Args:
        weights (list): A list of portfolio weights (must sum to 1.0).
        returns_matrix (list): A list of lists, where each inner list contains returns for one asset.
                               All assets must have the same number of observations.
        return_correlation (bool): If True, also return the correlation matrix.

    Returns:
        dict: A dictionary containing portfolio volatility, variance, and optionally correlation matrix.
              Returns error dict if inputs are invalid.
    """
    if not weights or not returns_matrix:
        print("Error: Weights and returns matrix cannot be empty.")
        return {"error": "Empty input data"}
    
    if len(weights) != len(returns_matrix):
        print(f"Error: Number of weights ({len(weights)}) must match number of assets ({len(returns_matrix)}).")
        return {"error": "Mismatched dimensions"}
    
    # Check if weights sum to 1.0 (with tolerance)
    weight_sum = sum(weights)
    if not np.isclose(weight_sum, 1.0, atol=0.01):
        print(f"Warning: Weights sum to {weight_sum:.4f}, not 1.0. Normalizing...")
        weights = [w / weight_sum for w in weights]
    
    # Check if all assets have same number of observations
    num_observations = len(returns_matrix[0])
    for i, asset_returns in enumerate(returns_matrix):
        if len(asset_returns) != num_observations:
            print(f"Error: Asset {i} has {len(asset_returns)} observations, expected {num_observations}.")
            return {"error": "Inconsistent observation counts"}
    
    # Convert to numpy arrays
    returns_array = np.array(returns_matrix)
    weights_array = np.array(weights)
    
    # Calculate covariance matrix
    cov_matrix = np.cov(returns_array)
    
    # Calculate portfolio variance
    # Portfolio Variance = w^T * Σ * w
    portfolio_variance = np.dot(weights_array, np.dot(cov_matrix, weights_array))
    
    # Calculate portfolio volatility (standard deviation)
    portfolio_volatility = np.sqrt(portfolio_variance)
    
    # Calculate individual asset volatilities
    individual_volatilities = [np.std(asset_returns, ddof=1) for asset_returns in returns_matrix]
    
    # Calculate correlation matrix if requested
    correlation_matrix = None
    if return_correlation:
        correlation_matrix = np.corrcoef(returns_array)
    
    result = {
        "portfolio_volatility": portfolio_volatility,
        "portfolio_variance": portfolio_variance,
        "annualized_volatility_daily": portfolio_volatility * np.sqrt(252),
        "weights": weights,
        "num_assets": len(weights),
        "num_observations": num_observations,
        "individual_volatilities": individual_volatilities,
    }
    
    if return_correlation:
        result["correlation_matrix"] = correlation_matrix.tolist()
        result["covariance_matrix"] = cov_matrix.tolist()
    
    print(f"✓ Portfolio Volatility: {portfolio_volatility:.6f}")
    print(f"  Annualized Volatility (252 days): {result['annualized_volatility_daily']*100:.2f}%")
    print(f"  Portfolio Variance: {portfolio_variance:.8f}")
    
    return result

if __name__ == "__main__":
    print("=== Portfolio Volatility Calculation Tool ===\n")
    
    # Example 1: Two-asset portfolio
    print("--- Example 1: Two-Asset Portfolio ---")
    asset1_returns = [0.01, -0.02, 0.015, -0.01, 0.02, 0.005, -0.015, 0.018, -0.008, 0.012]
    asset2_returns = [0.008, -0.015, 0.012, -0.008, 0.015, 0.003, -0.012, 0.014, -0.006, 0.010]
    
    weights_equal = [0.5, 0.5]
    
    result1 = calculate_portfolio_volatility(weights_equal, [asset1_returns, asset2_returns])
    if "error" not in result1:
        print(f"\nAsset 1 Volatility: {result1['individual_volatilities'][0]*100:.2f}%")
        print(f"Asset 2 Volatility: {result1['individual_volatilities'][1]*100:.2f}%")
        print(f"Portfolio Volatility: {result1['portfolio_volatility']*100:.2f}%")
        print("  → Note: Portfolio volatility < average of individual volatilities (diversification benefit)")
    
    # Example 2: Three-asset portfolio with different weights
    print("\n\n--- Example 2: Three-Asset Portfolio (Different Weights) ---")
    asset3_returns = [0.005, -0.010, 0.008, -0.005, 0.010, 0.002, -0.008, 0.009, -0.004, 0.007]
    
    weights_unequal = [0.5, 0.3, 0.2]
    
    result2 = calculate_portfolio_volatility(
        weights_unequal, 
        [asset1_returns, asset2_returns, asset3_returns],
        return_correlation=True
    )
    
    if "error" not in result2:
        print(f"\nWeights: {weights_unequal}")
        print(f"Individual Volatilities:")
        for i, vol in enumerate(result2['individual_volatilities']):
            print(f"  Asset {i+1}: {vol*100:.2f}%")
        print(f"\nCorrelation Matrix:")
        corr_matrix = np.array(result2['correlation_matrix'])
        for i in range(len(corr_matrix)):
            print(f"  {corr_matrix[i]}")
    
    # Example 3: Highly correlated vs lowly correlated assets
    print("\n\n--- Example 3: Impact of Correlation on Portfolio Risk ---")
    
    # Highly correlated assets
    asset_a = [0.01, -0.02, 0.015, -0.01, 0.02, 0.005, -0.015, 0.018, -0.008, 0.012]
    asset_b = [0.011, -0.019, 0.016, -0.009, 0.021, 0.006, -0.014, 0.019, -0.007, 0.013]  # Similar to asset_a
    
    result_high_corr = calculate_portfolio_volatility([0.5, 0.5], [asset_a, asset_b])
    
    # Lowly correlated assets
    asset_c = [0.01, -0.02, 0.015, -0.01, 0.02, 0.005, -0.015, 0.018, -0.008, 0.012]
    asset_d = [-0.008, 0.015, -0.010, 0.008, -0.015, -0.003, 0.012, -0.014, 0.006, -0.009]  # Negatively correlated
    
    result_low_corr = calculate_portfolio_volatility([0.5, 0.5], [asset_c, asset_d])
    
    if "error" not in result_high_corr and "error" not in result_low_corr:
        print(f"\nHighly Correlated Portfolio Volatility: {result_high_corr['portfolio_volatility']*100:.2f}%")
        print(f"Lowly Correlated Portfolio Volatility: {result_low_corr['portfolio_volatility']*100:.2f}%")
        print(f"Diversification Benefit: {(result_high_corr['portfolio_volatility'] - result_low_corr['portfolio_volatility'])*100:.2f}%")
    
    # Error cases
    print("\n\n--- Testing Error Cases ---")
    result_error1 = calculate_portfolio_volatility([0.5, 0.5], [asset1_returns])  # Mismatched
    result_error2 = calculate_portfolio_volatility([0.6, 0.5], [asset1_returns, asset2_returns])  # Weights don't sum to 1
