import yfinance as yf
import feedparser
from datetime import datetime
import time

# STOCK CATEGORIES

TECH_STOCKS = {
    "AAPL": "Apple Inc.",
    "GOOGL": "Alphabet Inc. (Google)",
    "MSFT": "Microsoft Corporation",
    "AMZN": "Amazon.com Inc.",
    "META": "Meta Platforms Inc. (Facebook)",
    "NVDA": "NVIDIA Corporation",
    "TSLA": "Tesla Inc."
}

FINANCE_STOCKS = {
    "JPM": "JPMorgan Chase & Co.",
    "BAC": "Bank of America Corporation",
    "WFC": "Wells Fargo & Company",
    "GS": "Goldman Sachs Group Inc.",
    "MS": "Morgan Stanley",
    "C": "Citigroup Inc."
}

HEALTHCARE_STOCKS = {
    "JNJ": "Johnson & Johnson",
    "PFE": "Pfizer Inc.",
    "UNH": "UnitedHealth Group Inc.",
    "ABBV": "AbbVie Inc.",
    "BMY": "Bristol Myers Squibb Company",
    "MRK": "Merck & Co. Inc."
}

CONSUMER_STOCKS = {
    "KO": "The Coca-Cola Company",
    "PG": "Procter & Gamble Company",
    "WMT": "Walmart Inc.",
    "HD": "The Home Depot Inc.",
    "MCD": "McDonald's Corporation",
    "NKE": "Nike Inc."
}

ENERGY_STOCKS = {
    "XOM": "Exxon Mobil Corporation",
    "CVX": "Chevron Corporation",
    "COP": "ConocoPhillips",
    "EOG": "EOG Resources Inc.",
    "SLB": "Schlumberger Limited"
}

ALL_STOCKS = {
    **TECH_STOCKS,
    **FINANCE_STOCKS,
    **HEALTHCARE_STOCKS,
    **CONSUMER_STOCKS,
    **ENERGY_STOCKS
}

# AGENT 1: NEWS FETCHER

class FreeNewsInfoExplorer:
    def get_company_news(self, company_name: str) -> str:
        try:
            feed_url = f"https://news.google.com/rss/search?q={company_name}+stock&hl=en&gl=US"
            feed = feedparser.parse(feed_url)
            news_summary = f"Latest news for {company_name}:\n"
            for entry in feed.entries[:3]:
                title = getattr(entry, "title", "").strip()
                if title:
                    news_summary += f"- {title}\n"
            if news_summary.strip().endswith(":"):
                news_summary += "- No recent news found."
            return news_summary
        except Exception:
            return f"Latest news about {company_name}:\n- No recent news found."

# AGENT 2: DATA FETCHER

class FreeDataExplorer:
    def get_company_financials(self, symbol: str) -> dict:
        try:
            ticker = yf.Ticker(symbol)
            info = getattr(ticker, "info", {}) or {}
            financials = getattr(ticker, "financials", None)

            data = {
                "info": {
                    "market_cap": info.get("marketCap"),
                    "pe_ratio": info.get("trailingPE"),
                    "sector": info.get("sector"),
                    "industry": info.get("industry"),
                    "profit_margin": info.get("profitMargins"),
                    "revenue_growth": info.get("revenueGrowth"),
                },
                "income_statements": {}
            }

            if financials is not None and hasattr(financials, "empty") and not financials.empty:
                try:
                    latest_col = financials.columns[0]
                    def get_val(row_name):
                        return float(financials.loc[row_name, latest_col]) if row_name in financials.index else None
                    data["income_statements"] = {
                        "total_revenue": get_val("Total Revenue"),
                        "net_income": get_val("Net Income"),
                        "operating_income": get_val("Operating Income"),
                        "year": str(getattr(latest_col, "year", latest_col)),
                    }
                except Exception:
                    pass

            return data
        except Exception as e:
            return {"error": f"Data fetch error: {str(e)}"}

# AGENT 3: ANALYST

class FreeAnalyst:
    def analyse(self, news: str, financials: dict) -> str:
        company_info = financials.get("info", {}) or {}
        fin_data = financials.get("income_statements", {}) or {}

        health_score = self._calculate_health_score(company_info, fin_data)

        def fmt_money(value):
            try:
                if value is None:
                    return "N/A"
                return f"${float(value):,.2f}"
            except Exception:
                return "N/A"

        def fmt_pct(value):
            try:
                if value is None:
                    return "N/A"
                return f"{float(value):.2%}"
            except Exception:
                return "N/A"

        analysis = f"""
COMPREHENSIVE FINANCIAL ANALYSIS

COMPANY FUNDAMENTALS:
- Market Cap: {fmt_money(company_info.get("market_cap"))}
- P/E Ratio: {company_info.get('pe_ratio', 'N/A')}
- Sector: {company_info.get("sector", "N/A")}
- Industry: {company_info.get("industry", "N/A")}
- Profit Margin: {fmt_pct(company_info.get("profit_margin"))}

FINANCIAL PERFORMANCE:
- Total Revenue: {fmt_money(fin_data.get("total_revenue"))}
- Net Income: {fmt_money(fin_data.get("net_income"))}
- Operating Income: {fmt_money(fin_data.get("operating_income"))}
- Financial Year: {fin_data.get("year", "N/A")}

MARKET SENTIMENT:
{news}

HEALTH SCORE: {health_score}/10
{self._interpret_score(health_score)}
""".strip()
        return analysis

    def _calculate_health_score(self, info: dict, fin_data: dict) -> int:
        score = 5.0
        try:
            pe = info.get("pe_ratio")
            if pe is not None:
                pe = float(pe)
                if 10 <= pe <= 25:
                    score += 1
                elif pe > 25:
                    score -= 0.5
        except Exception:
            pass

        try:
            pm = info.get("profit_margin")
            if pm is not None:
                pm = float(pm)
                if pm > 0.10:
                    score += 1
                elif pm < 0:
                    score -= 2
        except Exception:
            pass

        try:
            ni = fin_data.get("net_income")
            if ni is not None and float(ni) > 0:
                score += 1
        except Exception:
            pass

        try:
            score = round(score)
        except Exception:
            score = 5
        return max(1, min(10, int(score)))

    def _interpret_score(self, score: int) -> str:
        if score >= 8:
            return "🟢 EXCELLENT - Strong financial position"
        elif score >= 6:
            return "🟡 GOOD - Solid fundamentals"
        elif score >= 4:
            return "🟠 AVERAGE - Needs caution"
        else:
            return "🔴 POOR - High risk"


# AGENT 4: PRICE FETCHER

class FreeFinExpert:
    def get_current_stock_price(self, symbol: str) -> dict:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="5d")
            if hist is None or getattr(hist, "empty", True) or len(hist) < 2:
                return {"error": "Not enough price history"}
            current_price = float(hist["Close"].iloc[-1])
            prev_close = float(hist["Close"].iloc[-2])
            if prev_close <= 0:
                return {"error": "Invalid previous close"}
            change = current_price - prev_close
            change_percent = (change / prev_close) * 100.0
            if change_percent != change_percent:  # NaN check
                return {"error": "Change percent is NaN"}
            return {
                "current_price": current_price,
                "change": change,
                "change_percent": change_percent,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        except Exception as e:
            return {"error": f"Price fetch error: {str(e)}"}

    def _extract_health_score(self, analysis: str) -> int:
        try:
            for line in analysis.split("\n"):
                if "HEALTH SCORE:" in line:
                    right = line.split("HEALTH SCORE:", 1)[1].strip()
                    num_part = right.split("/", 1)[0].strip()  # FIXED
                    score = int(float(num_part))
                    return max(1, min(10, score))
        except Exception:
            pass
        return 5

    def _final_recommendation_from_score(self, score: int) -> str:
        if score >= 8:
            return "✅ STRONG BUY"
        elif score >= 6:
            return "✅ BUY"
        elif score >= 4:
            return "⏳ WAIT"
        else:
            return "❌ AVOID"

    def advise(self, analysis: str, symbol: str) -> str:
        price = self.get_current_stock_price(symbol)
        if "error" in price:
            price_line = f"Price: N/A | Reason: {price['error']} | Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        else:
            price_line = f"Price: ${price['current_price']:.2f} | Change: {price['change_percent']:+.2f}% | Time: {price['timestamp']}"

        score = self._extract_health_score(analysis)
        final_reco = self._final_recommendation_from_score(score)

        return f"""
🎯 RECOMMENDATION FOR {symbol}:
{price_line}

{analysis}

FINAL RECOMMENDATION:
{final_reco}
""".strip()

# MAIN PIPELINE

class FreeInvestmentAdvisorRAGPipeline:
    def __init__(self):
        self.news = FreeNewsInfoExplorer()
        self.data = FreeDataExplorer()
        self.analyst = FreeAnalyst()
        self.fin_expert = FreeFinExpert()

    def get_company_full_name(self, symbol: str) -> str:
        return ALL_STOCKS.get(symbol.upper(), f"Company ({symbol.upper()})")

    def run_analysis(self, symbol: str) -> str:
        name = self.get_company_full_name(symbol)
        print(f"\n🚀 Analyzing {name} ({symbol})")

        news_data = self.news.get_company_news(name)
        financials = self.data.get_company_financials(symbol)
        analysis = self.analyst.analyse(news_data, financials)

        return self.fin_expert.advise(analysis, symbol)

# MAIN PROGRAM

if __name__ == "__main__":
    pipeline = FreeInvestmentAdvisorRAGPipeline()

    sector_map = {
        "1": ("TECHNOLOGY", TECH_STOCKS),
        "2": ("FINANCE", FINANCE_STOCKS),
        "3": ("HEALTHCARE", HEALTHCARE_STOCKS),
        "4": ("CONSUMER", CONSUMER_STOCKS),
        "5": ("ENERGY", ENERGY_STOCKS),
        "6": ("ALL", ALL_STOCKS),
    }

    print("🎯 FREE STOCK ANALYSIS SYSTEM")
    print("=" * 50)
    print("1. TECH - Technology Stocks")
    print("2. FINANCE - Financial Services")
    print("3. HEALTHCARE - Healthcare & Pharmaceuticals")
    print("4. CONSUMER - Consumer Goods")
    print("5. ENERGY - Energy & Oil Companies")
    print("6. ALL - All Companies")
    print("=" * 50)

    raw_choice = input("Enter choice (1-6): ").strip()
    choice = None
    for token in raw_choice.split(","):
        t = token.strip()
        if t in sector_map:
            choice = t
            break
    if choice is None:
        choice = "1"

    sector_name, stocks = sector_map[choice]
    print(f"\n📋 {sector_name} Stocks:")
    for i, (sym, cname) in enumerate(stocks.items(), 1):
        print(f"{i}. {cname} ({sym})")

    selection = input("\nEnter numbers separated by commas OR 'ALL': ").strip()
    if selection.upper() == "ALL":
        selected = list(stocks.keys())
    else:
        try:
            idxs = [int(x.strip()) for x in selection.split(",") if x.strip().isdigit()]
            selected = [list(stocks.keys())[i - 1] for i in idxs if 1 <= i <= len(stocks)]
            if not selected:
                selected = list(stocks.keys())
        except Exception:
            selected = list(stocks.keys())

    for sym in selected:
        try:
            result_text = pipeline.run_analysis(sym)
            print("\n" + "=" * 80)
            print(result_text)
        except Exception as e:
            print("\n" + "=" * 80)
            print(f"❌ Error analyzing {sym}: {e}")
        time.sleep(1)
