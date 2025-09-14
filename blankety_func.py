import numpy as np
from scipy.interpolate import interp1d, UnivariateSpline


def impute_missing_values(series):
    """
    Impute missing values (nulls) in a list of lists using interpolation and polynomial fitting.
    """
    completed_series = []
    
    for signal in series:
        # Convert signal to a numpy array for easier manipulation
        signal = np.array(signal, dtype=np.float64)
        
        # Find indices of non-missing and missing values
        valid_indices = np.where(~np.isnan(signal))[0]  # Indices of known values
        missing_indices = np.where(np.isnan(signal))[0]  # Indices of missing values
        
        #print(f"Valid indices: {valid_indices}, Missing indices: {missing_indices}")
        
        # If no missing values, keep the signal as is
        if len(missing_indices) == 0:
            completed_series.append(signal.tolist())
            continue
        
        # Linear interpolation for missing values
        interp_func = interp1d(
            valid_indices,
            signal[valid_indices],
            kind="linear",
            fill_value="extrapolate"
        )
        filled = signal.copy()
        filled[missing_indices] = interp_func(missing_indices)

        # Optionally, use spline fit if enough valid points (>=4)
        if len(valid_indices) >= 4:
            try:
                spline = UnivariateSpline(valid_indices, signal[valid_indices], k=3, s=0)
                filled[missing_indices] = spline(missing_indices)
            except Exception:
                pass  # fallback to linear interpolation

        # Final signal (converted back to list)
        completed_series.append(filled.tolist())
    
    return completed_series