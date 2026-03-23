import pandas as pd

exchange_rate_file_path = r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Extracirriculars\[ML model]\Datasets\Calculation datasets\USD_EUR_CHF_DKK_JPY_GBP exchange rates.xlsx"

def load_exchange_rates(exchange_rate_file_path):
    """
    Load exchange rate data from Excel file
    """
    df_rates = pd.read_excel(exchange_rate_file_path)
    
    # Rename columns to remove colons for easier handling
    df_rates.columns = df_rates.columns.str.replace(':', '_')
    
    # Rename Year column to 'year' to match with revenue data
    df_rates = df_rates.rename(columns={'Year': 'year'})
    
    # --- FIX 1: Force year to integer so the merge works correctly ---
    df_rates['year'] = df_rates['year'].astype(int)
    
    print(f"Exchange rates loaded: {len(df_rates)} years")
    print(f"Currencies available: {df_rates.columns.tolist()}")
    print(f"Year column dtype in exchange rates: {df_rates['year'].dtype}")
    
    return df_rates


def convert_to_usd(df_long, exchange_rate_file_path):
    """
    Convert all revenue values to USD based on currency and year
    """
    # Load exchange rates
    df_rates = load_exchange_rates(exchange_rate_file_path)

    # --- FIX 2: Force year to integer in the revenue data too ---
    df_long['year'] = df_long['year'].astype(int)
    print(f"Year column dtype in revenue data: {df_long['year'].dtype}")

    # --- DEBUG: Check what currencies exist before merging ---
    print(f"\nUnique currencies in revenue data: {df_long['Currency'].unique()}")
    print(f"Sample of revenue data before merge:\n{df_long.head()}\n")
    
    # Merge revenue data with exchange rates on year
    df_merged = df_long.merge(df_rates, on='year', how='left')
    
    # --- DEBUG: Check if the merge worked by looking for NaNs in rate columns ---
    print(f"NaN count in GBP_USD after merge: {df_merged['GBP_USD'].isna().sum()}")
    print(f"Sample after merge:\n{df_merged.head()}\n")
    
    # Create a new column for USD revenue
    df_merged['revenue_usd'] = df_merged['revenue'].copy()
    
    # Map currency codes to exchange rate columns
    currency_map = {
        'GBP': 'GBP_USD',
        'CHF': 'CHF_USD',
        'DKK': 'DKK_USD',
        'JPY': 'JPY_USD',
        'EUR': 'EUR_USD',
        'USD': None  # USD doesn't need conversion
    }
    
    # Apply conversion for each currency
    for currency_code, rate_column in currency_map.items():
        if rate_column:  # Skip USD
            mask = df_merged['Currency'] == currency_code
            
            # --- DEBUG: Check if the mask is actually finding any rows ---
            print(f"Rows found for {currency_code}: {mask.sum()}")
            
            if mask.sum() > 0:
                df_merged.loc[mask, 'revenue_usd'] = (
                    df_merged.loc[mask, 'revenue'] * df_merged.loc[mask, rate_column]
                )
                print(f"Converted {mask.sum()} {currency_code} values to USD")
            else:
                print(f"WARNING: No rows found for {currency_code} - check currency column values match exactly")
    
    # Check for any unmapped currencies
    unmapped = df_merged[~df_merged['Currency'].isin(currency_map.keys())]['Currency'].unique()
    if len(unmapped) > 0:
        print(f"WARNING: Unmapped currencies found: {unmapped}")
    
    # Drop the exchange rate columns (keep the data clean)
    cols_to_drop = [col for col in df_merged.columns if '_USD' in col]
    df_merged = df_merged.drop(columns=cols_to_drop)
    
    print(f"\nConversion complete. Revenue_USD column added.")
    print(f"Sample of final data:\n{df_merged[['year', 'Currency', 'revenue', 'revenue_usd']].head(10)}")
    
    return df_merged