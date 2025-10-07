import requests

# Define the constant token
AUTH_TOKEN = "658|8tQAtHSEOFViOwJlK4wd9LRV73cGU1SxpCMIJKXx"

def get_market_data(from_date, to_date):
    """
    Fetch market data for the specified date range.

    :param from_date: Start date in the format 'dd-mm-yyyy'
    :param to_date: End date in the format 'dd-mm-yyyy'
    :return: Response data as JSON or an error message
    """
    url = "https://api.igxindia.com/api/v1/market-data-daily"
    headers = {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json"
    }
    params = {
        "fromDate": from_date,
        "toDate": to_date
    }

    try:
        response = requests.get(url, headers=headers, params=params, verify=False)  # verify=False to skip SSL verification
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx and 5xx)
        return response.json()  # Parse and return the JSON response

    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

def get_gixi_data():
    """
    Fetch GIXI data from the API.

    :return: Response data as JSON or an error message
    """
    url = "https://api.igxindia.com/api/v1/get-gixi-data-igxga"
    headers = {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, verify=False)  # verify=False to skip SSL verification
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx and 5xx)
        return response.json()  # Parse and return the JSON response
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

# Example usage
if __name__ == "__main__":
    # Call the get_market_data function
    from_date = "01-01-2024"
    to_date = "31-12-2024"
    market_data = get_market_data(from_date, to_date)
    print("Market Data:")
    print(market_data)
    
    # Call the get_gixi_data function
    gixi_data = get_gixi_data()
    print("\nGIXI Data:")
    print(gixi_data)