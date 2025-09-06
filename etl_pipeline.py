import pandas as pd
import sqlite3

def extract(filepath):
    # Load CSV data into DataFrame
    df = pd.read_csv(filepath)
    return df

def transform(df):
    # Drop rows with any null values
    df = df.dropna()
    
    # Filter successful rides by Booking Status
    df = df[df['Booking Status'].str.lower() == 'completed']
    
    # Standardize Vehicle Type strings
    df['Vehicle Type'] = df['Vehicle Type'].str.lower().str.strip()

    # Combine Date and Time columns into a single datetime column
    df['booking_time'] = pd.to_datetime(df['Date'] + ' ' + df['Time'], errors='coerce')
    df = df.dropna(subset=['booking_time'])
    
    # Use Booking Value as total revenue
    df['total_revenue'] = df['Booking Value']
    
    # Aggregate by Vehicle Type
    summary = df.groupby('Vehicle Type').agg(
        total_rides=pd.NamedAgg(column='Booking ID', aggfunc='count'),
        avg_revenue=pd.NamedAgg(column='total_revenue', aggfunc='mean'),
        avg_customer_rating=pd.NamedAgg(column='Customer Rating', aggfunc='mean')
    ).reset_index()
    
    return df, summary

def load(df, summary, db_path):
    # Connect to SQLite database
    conn = sqlite3.connect(db_path)
    
    # Load transformed rides dataframe
    df.to_sql('rides', conn, if_exists='replace', index=False)
    
    # Load summary dataframe
    summary.to_sql('ride_summary', conn, if_exists='replace', index=False)
    
    conn.close()

if __name__ == "__main__":
    FILE_PATH = r"C:\etl_pipeline\data\ncr_ride_bookings.csv"  # Update with your path
    DB_PATH = r"C:\etl_pipeline\data\uber_rides.db"            # Update with desired DB path

    # Extract
    raw_data = extract(FILE_PATH)

    # Transform
    transformed_data, summary_data = transform(raw_data)

    # Load
    load(transformed_data, summary_data, DB_PATH)

    print("ETL pipeline completed. Data loaded to", DB_PATH)
