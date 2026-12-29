import sys
import datetime
import csv
import math
import statistics


#Create a function to process the CSV and return the dates and prices for each asset
def load_price_data(filepath):
    #Open the file in 'read' mode
    with open(filepath, mode = "r", newline = "", encoding = "utf-8") as file:
        #Create an iterator to read the CSV file as a dictionary
        reader = csv.DictReader(file)
        #Raise an error in case no file name is provided or no 'date' column exists
        if not reader.fieldnames or "date" not in reader.fieldnames:
            raise ValueError("Error: The CSV file must include a 'date' column.")

        #Create a list containing the tickers for the different assets provided
        tickers = [col for col in reader.fieldnames if col != "date"]
        #Raise an error in case no assets are provided
        if not tickers:
            raise ValueError("Error: CSV must include at least one asset column")

        #Initialise a list to save the dates in the CSV file
        dates = []
        #Create a dictionary to save the prices for each asset as a list
        prices = {ticker: [] for ticker in tickers}

        #Iterate through each of the dictionary rows
        for row in reader:
            #Add the date of the row into the 'dates' list
            dates.append(datetime.date.fromisoformat(row["date"]))

            #Iterate through the tickers
            for ticker in tickers:
                #Add the price of the row into the list of the ticker
                prices[ticker].append(float(row[ticker]))

        #Check whether at least 2 dates have been provided to compute the metrics
        if len(dates) < 2:
            raise ValueError("Error: at least 2 dates are required to produce the report")

        return dates, prices

#Create a function to compute the returns of each asset
def compute_returns(prices):
    #Initialise a dictionary that will contain the returns for each asset
    returns = {}

    #Iterate through the tickers
    for ticker in prices.keys():
        #Initialise a list that will contain the returns for the asset
        returns[ticker] = []

        #Iterate through each of the prices to compute the returns
        for i in range(len(prices[ticker]) - 1):
            returns[ticker].append((prices[ticker][i+1] / prices[ticker][i]) - 1)

    return returns

#Create a function to compute CAGR (Compound Annual Growth Rage)
def compute_cagr(dates, prices):
    #Compute the number of years considering the difference between daily prices
    days = (dates[-1] - dates[0]).days
    years = days / 365.25

    #Raise an error in case an invalid value for the year is provided
    if years <= 0:
        raise ValueError("Error: an invalid value for 'year' has been provided")

    #Initialise a dictionary that will contain the CAGR for each asset
    cagr = {}

    #Iterate through the assets to compute its CAGR
    for ticker in prices.keys():
        #Compute the CAGR for the asset
        cagr[ticker] = (prices[ticker][-1] / prices[ticker][0]) ** (1 / years) - 1

    return cagr

#Create a function to compute the annualised volatility for each asset
def annualised_volatility(returns, periods_per_year = 252):
    #Initialise a dictionary that will contain the volatility for each asset
    volatility = {}

    for ticker in returns.keys():
        #Raise an error in case the ticker does not have enough information to compute volatility
        if len(returns[ticker]) < 2:
            raise ValueError("Error: there is not enough information to compute volatility")

        #Compute the annualised volatility for each asset
        volatility[ticker] = statistics.stdev(returns[ticker]) * math.sqrt(periods_per_year)

    return volatility

#Create a function to compute the Sharpe ratio for each asset
def compute_sharpe_ratio(cagr, volatility, rf_rate = 0.0):
    #Initialise a dictionary that will contain the Sharpe ratio for each asset
    sharpe_ratios = {}

    for ticker in volatility.keys():
        try:
            #Compute the Sharpe ratio for each asset
            sharpe_ratios[ticker] = (cagr[ticker] - rf_rate) / volatility[ticker]

        #Raise an error in case the function divides by 0 (volatility = 0)
        except ZeroDivisionError:
            raise ValueError(f"Error: zero volatility for '{ticker}', cannot compute Sharpe ratio")

    return sharpe_ratios

#Create a function to compute max drawdown for each asset
def compute_max_drawdown(prices):   
    #Initialise a dictionary to save the maximum drawdown for each asset
    max_drawdowns = {}

    for ticker in prices.keys():

        #Raise an error in case an asset has no provided prices
        if not prices[ticker]:
            raise ValueError(f"Error: prices were not provided for {ticker}")

        #Initialise a variable to save the highest price for each asset
        peak_price = prices[ticker][0]

        #Initialise a variable to save the maximum drawdown for the asset
        max_drawdown = 0.0

        for price in prices[ticker]:

            #Update the peak in case the current price is higher
            if price > peak_price:
                peak_price = price

            drawdown = (price - peak_price) / peak_price

            #Update the maximum drawdown in case the current drawdown is higher
            if drawdown < max_drawdown:
                max_drawdown = drawdown

        #Save the maximum drawdown for the current asset
        max_drawdowns[ticker] = max_drawdown

    return max_drawdowns

#Create a function to compute the returns of the portfolio
def compute_portfolio_returns(returns, weights):
    #Create a list that contains the list of tickers for the considered assets
    tickers = list(returns.keys())

    #Raise an error in case an asset does not have a weight
    if len(weights) != len(tickers):
        raise ValueError("Error: number of weights must match the number of assets")

    #Define the number of periods that are being considered to compute portfolio returns
    num_periods = len(returns[tickers[0]])

    #Raise an error in case there are missing returns for any of the assets
    if any(len(returns[ticker]) != num_periods for ticker in tickers):
        raise ValueError("Error: number of periods does not match for every asset")

    #Create a list to contain portfolio returns
    portfolio_returns = []

    #Iterate through each period to obtain the corresponding return for each asset
    for t in range(num_periods):
        #Compute the return for a single period iterating through a dictionary (ticker: weight)
        period_return = sum(weight * returns[ticker][t] for ticker, weight in zip(tickers, weights))

        #Add the period return to the list of portfolio returns
        portfolio_returns.append(period_return)

    return portfolio_returns

#Create a function to compute the values of the portfolio in each period
def compute_portfolio_values(portfolio_returns, initial_value = 1.0):
    #Create a list to store the value of the portfolio in each period
    portfolio_values = [initial_value]

    #Iterate through the period returns to compute the cumulative portfolio value for each period
    for r in portfolio_returns:
        #Compute the value for a single period
        portfolio_value = portfolio_values[-1] * (1 + r)

        #Include the updated value into the list
        portfolio_values.append(portfolio_value)

    return portfolio_values


def main():
    #Obtain the name of the files containing the information to create the report
    assets_file = input("What is the name of the file containing the assets that want to be analysed? ")

    #Raise an error in the case the file does not exist
    if not assets_file:
        sys.exit("Error: No file name was provided.")

    try:
        #Obtain the dates and the list of prices for each of the assets
        dates, prices = load_price_data(assets_file)

    #Raise an error if the file is not found
    except FileNotFoundError:
        sys.exit(f"Error: File '{assets_file}' not found.")
    #Raise an error in case an invalid value is provided
    except ValueError as e:
        sys.exit(f"Error: {e}")

    try:
        #Ask the user for the weights and convert those into decimal numbers
        weights = input("Which are the weights of the assets? ").split()
        weights = [float(weight) for weight in weights]

        #Raise an error if no weights are provided
        if not weights:
            sys.exit("Error: no weights were provided")

        #Raise an error if a negative wieght is provided
        elif any(weight < 0 for weight in weights):
            sys.exit("Error: negative weights were provided")

        #Raise an error in case weights do not add up to 1
        elif not math.isclose(sum(weights), 1.0, abs_tol = 1e-6):
            sys.exit("Error: weights do not add to 1, please check")

        #Raise an error in case the user does not provide a weight for each asset
        elif len(weights) != len(prices.keys()):
            sys.exit("Error: the length of the weights and number of tickers does not match")

    #Raise an error if an invalid value is provided
    except ValueError as e:
        sys.exit(f"Error: {e}")

    try:
        #Ask the user for the risk-free weight
        rf_rate = float(input("What is the assumed risk-free rate? "))
        #Raise an error in case a negative risk-free rate is provided
        if rf_rate < 0:
            sys.exit("Error: risk-free rate cannot be negative")

    #Raise an error if an invalid value is provided
    except ValueError as e:
        sys.exit(f"Error: {e}")

    """
    1. Compute per-asset metrics
    """

    returns = compute_returns(prices)
    cagrs = compute_cagr(dates, prices)
    volatilities = annualised_volatility(returns)
    sharpe_ratios = compute_sharpe_ratio(cagrs, volatilities, rf_rate)
    max_drawdowns = compute_max_drawdown(prices)

    """
    2. Compute portfolio-level metrics
    """

    portfolio_returns = compute_portfolio_returns(returns, weights)
    portfolio_values = compute_portfolio_values(portfolio_returns)

    port_cagr = compute_cagr(dates, {"PORTFOLIO": portfolio_values})["PORTFOLIO"]
    port_volatility = annualised_volatility({"PORTFOLIO": portfolio_returns})["PORTFOLIO"]
    port_sharpe_ratio = compute_sharpe_ratio(
        {"PORTFOLIO": port_cagr}, {"PORTFOLIO": port_volatility}, rf_rate
    )["PORTFOLIO"]
    port_max_drawdown = compute_max_drawdown({"PORTFOLIO": portfolio_values})["PORTFOLIO"]

    """
    3. Print summary table
    """

    #Print the report heading row
    print(f"\n{'Asset': <12} {'CAGR': >10} {'Volatility': >12} {'Sharpe': >10} {'Max Drawdown': >12}")
    #Print a separator to distinguish the sections in the report
    print("-" * 60)

    #Iterate through the several tickers to print asset-specific metrics
    for ticker in prices.keys():
        sharpe_str = f"{sharpe_ratios[ticker]:.2f}"
        print(
            f"{ticker: <12} "
            f"{cagrs[ticker]: >10.2%} "
            f"{volatilities[ticker]: >12.2%} "
            f"{sharpe_str: >10} "
            f"{max_drawdowns[ticker]: >12.2%} "
        )

    print("-" * 60)

    port_sharpe_str = f"{port_sharpe_ratio:.2f}"

    #Print the general portfolio metrics
    print(
        f"{'PORTFOLIO': <12} "
        f"{port_cagr: >10.2%} "
        f"{port_volatility: >12.2%} "
        f"{port_sharpe_str: >10} "
        f"{port_max_drawdown: >12.2%}"
    )

if __name__ == "__main__":
    main()
