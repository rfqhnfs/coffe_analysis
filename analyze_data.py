import pandas as pd

# Load the dataset
df = pd.read_csv("c:/Users/RIFQI/Documents/UPWORK/Bjorn Low/df_selected.csv")

# Basic info
print("Head:")
print(df.head())
print("\nInfo:")
print(df.info())
print("\nDescribe:")
print(df.describe())

# Check unique values for categorical columns
print("\nUnique Roasts:")
print(df['roast'].unique())
print("\nUnique Origins:")
print(df['origin_country'].unique())
print("\nUnique Processes:")
print(df['processing_method'].unique().tolist())

# Check price distribution
print("\nPrice stats:")
print(df['price_per_kg'].describe())

# Check score distribution
print("\nScore stats:")
print(df['cupping_score'].describe())
