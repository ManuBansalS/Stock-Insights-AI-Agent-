import base64
import io
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

def get_stock_price(ticker: str) -> dict:
    # Fetches the current price and previous close for a given stock ticker.
    try:
        stock = yf.Ticker(ticker)
        history = stock.history(period="5d")
        if history.empty and not ticker.endswith('.NS'):
            ticker = f"{ticker}.NS"
            stock = yf.Ticker(ticker)
            history = stock.history(period="5d")
        if history.empty:
            return {"error": f"No price data found for {ticker}."}
        current_price = history["Close"].iloc[-1]
        previous_close = history["Close"].iloc[-2] if len(history) > 1 else None
        
        return {
            "ticker": ticker,
            "current_price": round(current_price, 2),
            "previous_close": round(previous_close, 2) if previous_close else None
        }
    except Exception as e:
        return {"error": str(e)}

def get_historical_data(ticker: str, days: int) -> dict:
    # Fetches historical Open, Close, High, and Low data for the last N days.
    try:
        stock = yf.Ticker(ticker)
        period = f"{days}d"
        history = stock.history(period=period)
        if history.empty and not ticker.endswith('.NS'):
            ticker = f"{ticker}.NS"
            stock = yf.Ticker(ticker)
            history = stock.history(period=period)
        if history.empty:
            return {"error": f"No historical data found for {ticker}."}
        
        # Convert index to string for JSON serialization
        history.index = history.index.strftime('%Y-%m-%d')
        
        data = history[["Open", "High", "Low", "Close"]].round(2).to_dict(orient="index")
        return {
            "ticker": ticker,
            "data": data
        }
    except Exception as e:
        return {"error": str(e)}

def get_stock_fundamentals(ticker: str) -> dict:
    # Fetches PE Ratio, Market Cap, and EPS for a given stock ticker.
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        if (not info or len(info) <= 2) and not ticker.endswith('.NS'):
            ticker = f"{ticker}.NS"
            stock = yf.Ticker(ticker)
            info = stock.info
        
        return {
            "ticker": ticker,
            "market_cap": info.get("marketCap", "N/A"),
            "pe_ratio": info.get("trailingPE", "N/A"),
            "eps": info.get("trailingEps", "N/A")
        }
    except Exception as e:
        return {"error": str(e)}

def compare_stocks(tickers: list[str]) -> dict:
    # Compres multiple stocks by fetching their % change over the last 1 month and summarizing their performance.
    try:
        comparison_data = {}
        for ticker in tickers:
            stock = yf.Ticker(ticker)
            history = stock.history(period="1mo")
            if (history.empty or len(history) < 2) and not ticker.endswith('.NS'):
                ticker = f"{ticker}.NS"
                stock = yf.Ticker(ticker)
                history = stock.history(period="1mo")
            if history.empty or len(history) < 2:
                comparison_data[ticker] = {"error": "Not enough data"}
                continue
                
            start_price = history["Close"].iloc[0]
            end_price = history["Close"].iloc[-1]
            percent_change = ((end_price - start_price) / start_price) * 100
            
            comparison_data[ticker] = {
                "start_price_1mo_ago": round(start_price, 2),
                "current_price": round(end_price, 2),
                "percent_change_1mo": round(percent_change, 2)
            }
        return {"comparison": comparison_data}
    except Exception as e:
        return {"error": str(e)}

def get_stock_news(ticker: str) -> dict:
    # Fetches the latest news headlines, source, and summary for a given stock ticker.
    try:
        stock = yf.Ticker(ticker)
        news = stock.news
        if not news and not ticker.endswith('.NS'):
            ticker = f"{ticker}.NS"
            stock = yf.Ticker(ticker)
            news = stock.news
        if not news:
            return {"message": f"No recent news found for {ticker}."}
            
        formatted_news = []
        for article in news[:5]: # Return top 5 news articles
            formatted_news.append({
                "title": article.get("title", ""),
                "publisher": article.get("publisher", ""),
                "link": article.get("link", "")
            })
        return {
            "ticker": ticker,
            "news": formatted_news
        }
    except Exception as e:
        return {"error": str(e)}

def chart_visualization(ticker: str, days: int) -> str:
    """
    Generates a line chart of the stock's closing price over the specified number of days
    and returns a markdown image string containing the base64 encoded chart.
    This should be directly displayed to the user.
    """
    try:
        stock = yf.Ticker(ticker)
        period = f"{days}d"
        history = stock.history(period=period)
        
        if history.empty and not ticker.endswith('.NS'):
            ticker = f"{ticker}.NS"
            stock = yf.Ticker(ticker)
            history = stock.history(period=period)
            
        if history.empty:
            return f"Error: No data to chart for {ticker}."
            
        plt.figure(figsize=(10, 5))
        plt.plot(history.index, history['Close'], marker='o', linestyle='-')
        plt.title(f"{ticker} Stock Price Over Last {days} Days")
        plt.xlabel("Date")
        plt.ylabel("Close Price")
        plt.grid(True)
        plt.tight_layout()
        
        # Save to BytesIO buffer
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        file_name = f"chart_{ticker}.png"
        plt.savefig(file_name, format='png')
        plt.close()
        
        return f"Chart successfully generated and saved localy as '{file_name}'. Please open this file in your folder to view it!"
    except Exception as e:
        return f"Error creating chart: {str(e)}"
