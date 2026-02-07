import pandas as pd

# Load data
df = pd.read_csv('c:/Users/RIFQI/Documents/UPWORK/Bjorn Low/df_selected.csv')

# Clean price column
df['price_per_kg'] = pd.to_numeric(df['price_per_kg'], errors='coerce')

# Filter data
filtered_df = df[(df['price_per_kg'] >= 12) & (df['price_per_kg'] <= 17)]

print(f"Found {len(filtered_df)} coffees in the price range €12 - €17 per kg.")
print("\nSample rows:")
# Select relevant columns for clear viewing
cols_to_show = ['coffee_name', 'price_per_kg', 'size_grams', 'origin_country', 'roast']
print(filtered_df[cols_to_show].head(10).to_string(index=False))
