\
def monitor_key_risk_indicators(kri_data: dict, thresholds: dict) -> list:
    """
    Monitors Key Risk Indicators (KRIs) against predefined thresholds.

    Args:
        kri_data (dict): A dictionary of current KRI values. 
                         Example: {"failed_transactions_rate": 0.06, "system_latency_ms": 120}.
        thresholds (dict): A dictionary of thresholds for each KRI.
                           Example: {"failed_transactions_rate": {"warning": 0.03, "critical": 0.05},
                                     "system_latency_ms": {"warning": 100, "critical": 150}}.

    Returns:
        list: A list of alerts (strings) for KRIs breaching their thresholds.
    """
    alerts = []
    print(f"Monitoring KRI data: {kri_data} against thresholds: {thresholds}")
    for kri_name, current_value in kri_data.items():
        if kri_name in thresholds:
            kri_thresholds = thresholds[kri_name]
            if "critical" in kri_thresholds and current_value >= kri_thresholds["critical"]:
                alerts.append(f"CRITICAL ALERT: {kri_name} ({current_value}) has breached critical threshold ({kri_thresholds['critical']}).")
            elif "warning" in kri_thresholds and current_value >= kri_thresholds["warning"]:
                alerts.append(f"WARNING: {kri_name} ({current_value}) has breached warning threshold ({kri_thresholds['warning']}).")
            else:
                alerts.append(f"INFO: {kri_name} ({current_value}) is within acceptable limits.")
        else:
            alerts.append(f"INFO: No threshold defined for KRI '{kri_name}'. Value: {current_value}.")
            
    return alerts

if __name__ == "__main__":
    # Example Usage
    current_kris = {
        "failed_transactions_rate": 0.055, # Breaches critical
        "system_latency_ms": 110,        # Breaches warning
        "customer_complaints_daily": 5   # Within limits (assuming a threshold)
    }
    defined_thresholds = {
        "failed_transactions_rate": {"warning": 0.02, "critical": 0.05},
        "system_latency_ms": {"warning": 100, "critical": 150},
        "customer_complaints_daily": {"warning": 10, "critical": 20}
    }

    triggered_alerts = monitor_key_risk_indicators(current_kris, defined_thresholds)
    print("\\nKRI Monitoring Alerts:")
    for alert in triggered_alerts:
        print(f"- {alert}")

    current_kris_ok = {
        "failed_transactions_rate": 0.01,
        "system_latency_ms": 80,
        "data_breach_attempts_weekly": 0 # New KRI without threshold
    }
    triggered_alerts_ok = monitor_key_risk_indicators(current_kris_ok, defined_thresholds)
    print("\\nKRI Monitoring Alerts (All OK or New):")
    for alert in triggered_alerts_ok:
        print(f"- {alert}")
