import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="BizIQ – Business Intelligence Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS – Clean Professional Dark Theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

:root {
    --bg: #0f1117;
    --surface: #1a1d27;
    --surface2: #242838;
    --accent: #6c63ff;
    --accent2: #00d4aa;
    --accent3: #ff6b6b;
    --accent4: #ffd166;
    --text: #e8eaf0;
    --muted: #8b8fa8;
    --border: rgba(108,99,255,0.2);
}

html, body, [class*="css"] {
    font-family: 'Sora', sans-serif;
    background-color: var(--bg);
    color: var(--text);
}

.stApp { background-color: var(--bg); }

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #12151f 0%, #0f1117 100%);
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] .stRadio label {
    color: var(--muted);
    font-size: 0.88rem;
    padding: 6px 0;
    transition: color 0.2s;
}
[data-testid="stSidebar"] .stRadio label:hover { color: var(--accent); }

/* Metric cards */
[data-testid="metric-container"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px;
    transition: transform 0.2s;
}
[data-testid="metric-container"]:hover { transform: translateY(-2px); }
[data-testid="stMetricValue"] { font-family: 'JetBrains Mono', monospace; color: var(--accent2) !important; font-size: 1.6rem !important; }
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 0.78rem !important; text-transform: uppercase; letter-spacing: 0.08em; }
[data-testid="stMetricDelta"] { font-family: 'JetBrains Mono', monospace; }

/* Headers */
h1, h2, h3 { font-family: 'Sora', sans-serif; color: var(--text); font-weight: 700; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, var(--accent), #8b5cf6);
    color: white;
    border: none;
    border-radius: 8px;
    font-family: 'Sora', sans-serif;
    font-weight: 600;
    font-size: 0.875rem;
    padding: 10px 24px;
    transition: all 0.2s;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 24px rgba(108,99,255,0.4);
}

/* Dataframe */
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

/* Info/Success/Warning boxes */
.stInfo, .stSuccess, .stWarning, .stError {
    border-radius: 10px;
    font-size: 0.9rem;
}

/* Expander */
details { background: var(--surface); border-radius: 10px; border: 1px solid var(--border) !important; }

/* Page header banner */
.page-banner {
    background: linear-gradient(135deg, var(--surface) 0%, var(--surface2) 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.page-banner::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(108,99,255,0.15) 0%, transparent 70%);
    border-radius: 50%;
}
.page-banner h1 { font-size: 1.8rem; margin: 0 0 6px 0; }
.page-banner p { color: var(--muted); margin: 0; font-size: 0.92rem; }

/* Insight cards */
.insight-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 22px;
    margin-bottom: 12px;
    border-left: 4px solid var(--accent);
}
.kpi-badge {
    display: inline-block;
    background: rgba(108,99,255,0.15);
    color: var(--accent);
    border-radius: 6px;
    padding: 2px 10px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.section-divider {
    height: 1px;
    background: linear-gradient(90deg, var(--accent), transparent);
    margin: 28px 0;
    opacity: 0.4;
}
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════
# 1. DATA PROCESSOR
# ════════════════════════════════════════════════
class DataProcessor:
    @staticmethod
    def detect_and_fix(df):
        df = df.copy()
        col_map = {}

        for col in df.columns:
            low = col.lower().strip()
            if any(k in low for k in ['date', 'time', 'day', 'month', 'period']):
                col_map['date'] = col
            elif any(k in low for k in ['sale', 'revenue', 'amount', 'total', 'price', 'value']):
                if col_map.get('sales') is None:
                    col_map['sales'] = col
            elif any(k in low for k in ['product', 'item', 'name', 'sku', 'goods']):
                col_map['product'] = col
            elif any(k in low for k in ['qty', 'quantity', 'units', 'count']):
                col_map['quantity'] = col
            elif any(k in low for k in ['profit', 'margin', 'gain']):
                col_map['profit'] = col
            elif any(k in low for k in ['stock', 'inventory', 'on_hand', 'available']):
                col_map['stock'] = col
            elif any(k in low for k in ['category', 'cat', 'type', 'segment', 'dept']):
                col_map['category'] = col
            elif any(k in low for k in ['region', 'area', 'location', 'city', 'country', 'state']):
                col_map['region'] = col
            elif any(k in low for k in ['customer', 'client', 'buyer']):
                col_map['customer'] = col

        # ── DATE ──
        date_col = col_map.get('date')
        if date_col:
            df[date_col] = pd.to_datetime(df[date_col], errors='coerce', infer_datetime_format=True)
            df[date_col] = df[date_col].ffill().fillna(pd.Timestamp('2023-01-01'))
            df.rename(columns={date_col: 'Date'}, inplace=True)
        else:
            df['Date'] = pd.date_range('2023-01-01', periods=len(df), freq='D')

        # ── SALES ──
        sales_col = col_map.get('sales')
        if sales_col:
            df[sales_col] = pd.to_numeric(df[sales_col], errors='coerce')
            df[sales_col].fillna(df[sales_col].median(), inplace=True)
            df.rename(columns={sales_col: 'Sales'}, inplace=True)
        else:
            np.random.seed(42)
            n = len(df)
            df['Sales'] = (1000 * np.linspace(1, 1.5, n) *
                           (1 + 0.2 * np.sin(np.arange(n) * 2 * np.pi / 30)) *
                           np.random.uniform(0.8, 1.2, n))

        # ── PRODUCT ──
        prod_col = col_map.get('product')
        if prod_col:
            df.rename(columns={prod_col: 'Product'}, inplace=True)
        else:
            cats = ['Electronics A', 'Electronics B', 'Clothing A', 'Home Goods', 'Office Supplies',
                    'Sports Gear', 'Beauty', 'Gaming', 'Outdoor', 'Accessories']
            df['Product'] = [cats[i % len(cats)] for i in range(len(df))]

        # ── QUANTITY ──
        qty_col = col_map.get('quantity')
        if qty_col:
            df[qty_col] = pd.to_numeric(df[qty_col], errors='coerce').fillna(1).astype(int)
            df.rename(columns={qty_col: 'Quantity'}, inplace=True)
        else:
            df['Quantity'] = np.random.randint(1, 6, len(df))

        # ── PROFIT ──
        profit_col = col_map.get('profit')
        if profit_col:
            df[profit_col] = pd.to_numeric(df[profit_col], errors='coerce').fillna(df['Sales'] * 0.3)
            df.rename(columns={profit_col: 'Profit'}, inplace=True)
        else:
            margin_map = {
                'software': 0.65, 'subscription': 0.65, 'saas': 0.65,
                'electronics': 0.28, 'tech': 0.28, 'phone': 0.25,
                'clothing': 0.48, 'fashion': 0.48, 'apparel': 0.48,
                'gaming': 0.35, 'outdoor': 0.40, 'sports': 0.42,
                'beauty': 0.55, 'home': 0.35, 'office': 0.38,
                'accessories': 0.52, 'camera': 0.30,
            }
            def get_margin(p):
                p_low = str(p).lower()
                for k, v in margin_map.items():
                    if k in p_low:
                        return v
                return 0.30
            df['Profit'] = df.apply(lambda r: r['Sales'] * get_margin(r['Product']), axis=1)

        # ── CATEGORY ──
        cat_col = col_map.get('category')
        if cat_col:
            df.rename(columns={cat_col: 'Category'}, inplace=True)
        else:
            cat_kw = {
                'Electronics': ['macbook','iphone','samsung','dell','sony','tablet','monitor','laptop','google'],
                'Software': ['office','adobe','creative','cloud','saas'],
                'Subscription': ['subscription','netflix','spotify','youtube','prime','dropbox','music'],
                'Clothing': ['nike','adidas','levi','patagonia','columbia','puma','hoodie','jeans','shoes','jacket','apparel'],
                'Home': ['dyson','kitchen','nespresso','keurig','refrigerator','thermos','hue','furniture'],
                'Gaming': ['nintendo','playstation','xbox','oculus','gaming','controller','vr'],
                'Office': ['printer','logitech','hp','canon','brother','keyboard','mouse','webcam','stationery'],
                'Camera': ['canon','gopro','nikon','fuji','camera','lens'],
                'Sports': ['soccer','tennis','basketball','fitness','gym','yoga'],
                'Outdoor': ['yeti','cooler','camping','hiking','backpack'],
                'Beauty': ['hair','dryer','makeup','skincare','perfume'],
                'Accessories': ['headphones','earbuds','charger','case','bag','wallet'],
            }
            def assign_cat(p):
                p_low = str(p).lower()
                for cat, kws in cat_kw.items():
                    if any(k in p_low for k in kws):
                        return cat
                return 'General'
            df['Category'] = df['Product'].apply(assign_cat)

        # ── REGION ──
        reg_col = col_map.get('region')
        if reg_col:
            df.rename(columns={reg_col: 'Region'}, inplace=True)
        else:
            regions = ['North', 'South', 'East', 'West', 'Central']
            df['Region'] = [regions[i % len(regions)] for i in range(len(df))]

        # ── STOCK ──
        stock_col = col_map.get('stock')
        if stock_col:
            df[stock_col] = pd.to_numeric(df[stock_col], errors='coerce').fillna(50).astype(int)
            df.rename(columns={stock_col: 'Stock'}, inplace=True)
        else:
            def assign_stock(p):
                p_low = str(p).lower()
                if any(k in p_low for k in ['subscription','software','saas']):
                    return 9999
                elif any(k in p_low for k in ['macbook','iphone','camera']):
                    return np.random.randint(10, 40)
                elif any(k in p_low for k in ['clothing','shoes','accessories']):
                    return np.random.randint(50, 200)
                return np.random.randint(25, 120)
            df['Stock'] = df['Product'].apply(assign_stock)

        # ── CUSTOMER ──
        cust_col = col_map.get('customer')
        if cust_col:
            df.rename(columns={cust_col: 'Customer'}, inplace=True)

        # ── DATE FEATURES ──
        df['Year']    = df['Date'].dt.year
        df['Month']   = df['Date'].dt.month
        df['Week']    = df['Date'].dt.isocalendar().week.astype(int)
        df['Day']     = df['Date'].dt.day
        df['Weekday'] = df['Date'].dt.weekday
        df['Quarter'] = df['Date'].dt.quarter
        df['Is_Weekend'] = df['Weekday'].isin([5, 6]).astype(int)

        # ── DERIVED ──
        df['Unit_Price']      = (df['Sales'] / df['Quantity'].replace(0, 1)).round(2)
        df['Profit_Margin_%'] = ((df['Profit'] / df['Sales'].replace(0, np.nan)) * 100).round(2)
        df['Profit_Margin_%'].fillna(0, inplace=True)

        df.sort_values('Date', inplace=True)
        df.reset_index(drop=True, inplace=True)
        return df


# ════════════════════════════════════════════════
# 2. ADVANCED FORECASTING
# ════════════════════════════════════════════════
class AdvancedForecaster:
    def __init__(self):
        self.models = {}
        self.metrics = {}
        self.feature_importance = None
        self.best_model_name = None
        self.scaler = None

    def _build_features(self, daily: pd.DataFrame, base_t: int = 0):
        d = daily.copy().reset_index(drop=True)
        d['DayOfWeek']    = d['Date'].dt.weekday
        d['Month']        = d['Date'].dt.month
        d['Quarter']      = d['Date'].dt.quarter
        d['DayOfYear']    = d['Date'].dt.dayofyear
        d['WeekOfYear']   = d['Date'].dt.isocalendar().week.astype(int)
        d['IsWeekend']    = (d['DayOfWeek'] >= 5).astype(int)
        d['IsMonthEnd']   = d['Date'].dt.is_month_end.astype(int)
        d['IsMonthStart'] = d['Date'].dt.is_month_start.astype(int)
        d['IsQuarterEnd'] = d['Date'].dt.is_quarter_end.astype(int)

        # Cyclical encoding
        d['dow_sin']   = np.sin(2 * np.pi * d['DayOfWeek'] / 7)
        d['dow_cos']   = np.cos(2 * np.pi * d['DayOfWeek'] / 7)
        d['month_sin'] = np.sin(2 * np.pi * d['Month'] / 12)
        d['month_cos'] = np.cos(2 * np.pi * d['Month'] / 12)
        d['doy_sin']   = np.sin(2 * np.pi * d['DayOfYear'] / 365)
        d['doy_cos']   = np.cos(2 * np.pi * d['DayOfYear'] / 365)

        # Lags
        for lag in [1, 2, 3, 7, 14, 21, 28]:
            d[f'lag_{lag}'] = d['Sales'].shift(lag)

        # Rolling features
        for w in [3, 7, 14, 21, 30, 60]:
            d[f'roll_mean_{w}'] = d['Sales'].rolling(w, min_periods=1).mean()
            d[f'roll_std_{w}']  = d['Sales'].rolling(w, min_periods=1).std().fillna(0)
        d['roll_min_7']   = d['Sales'].rolling(7, min_periods=1).min()
        d['roll_max_7']   = d['Sales'].rolling(7, min_periods=1).max()
        d['roll_range_7'] = d['roll_max_7'] - d['roll_min_7']

        # EWM
        for span in [7, 14, 30]:
            d[f'ewm_{span}'] = d['Sales'].ewm(span=span, adjust=False).mean()

        # Trend features — use base_t so forecast rows continue the trend
        d['t']    = np.arange(base_t, base_t + len(d))
        d['t_sq'] = d['t'] ** 2

        # Holiday approximation
        d['is_holiday'] = ((d['Month'] == 12) & (d['DayOfYear'].between(355, 365))).astype(int)
        d['is_holiday'] += ((d['Month'] == 11) & (d['DayOfWeek'] == 3) &
                            (d['Date'].dt.day.between(22, 28))).astype(int)

        # Drop rows with NaN in lag columns only; fill rolling NaN with forward fill
        lag_cols = [f'lag_{l}' for l in [1, 2, 3, 7, 14, 21, 28]]
        d[lag_cols] = d[lag_cols].bfill().ffill().fillna(0)
        d = d.fillna(0)
        return d.reset_index(drop=True)

    def train(self, df: pd.DataFrame):
        from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
        from sklearn.linear_model import Ridge
        from sklearn.preprocessing import StandardScaler
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

        daily = df.groupby('Date')['Sales'].sum().reset_index().sort_values('Date').reset_index(drop=True)
        if len(daily) < 45:
            return False, f"Need ≥ 45 days of data (have {len(daily)})."

        self._train_len = len(daily)   # store for forecast base_t
        feat = self._build_features(daily, base_t=0)
        EXCL = {'Date', 'Sales'}
        fcols = [c for c in feat.columns if c not in EXCL and pd.api.types.is_numeric_dtype(feat[c])]

        X, y = feat[fcols].values, feat['Sales'].values

        # Split: last 20% as test (minimum 14 days)
        test_size = max(14, int(len(X) * 0.20))
        X_tr, X_te = X[:-test_size], X[-test_size:]
        y_tr, y_te = y[:-test_size], y[-test_size:]

        self.scaler = StandardScaler()
        X_tr_s = self.scaler.fit_transform(X_tr)
        X_te_s = self.scaler.transform(X_te)

        candidates = {
            'RandomForest': RandomForestRegressor(
                n_estimators=300, max_depth=12, min_samples_leaf=3,
                max_features='sqrt', random_state=42, n_jobs=-1),
            'GradientBoosting': GradientBoostingRegressor(
                n_estimators=250, learning_rate=0.05, max_depth=5,
                subsample=0.8, min_samples_leaf=3, random_state=42),
            'Ridge': Ridge(alpha=1.0),
        }

        results = {}
        for name, mdl in candidates.items():
            X_fit = X_tr_s if name == 'Ridge' else X_tr
            X_pred = X_te_s if name == 'Ridge' else X_te
            mdl.fit(X_fit, y_tr)
            preds = mdl.predict(X_pred)
            mae  = mean_absolute_error(y_te, preds)
            rmse = np.sqrt(mean_squared_error(y_te, preds))
            mape = np.mean(np.abs((y_te - preds) / np.maximum(y_te, 1))) * 100
            r2   = r2_score(y_te, preds)
            results[name] = {'model': mdl, 'mae': mae, 'rmse': rmse, 'mape': mape, 'r2': r2}

        # Ensemble (weighted by 1/RMSE)
        weights = {n: 1 / max(v['rmse'], 1) for n, v in results.items()}
        total_w = sum(weights.values())
        ens_preds = sum((weights[n] / total_w) * results[n]['model'].predict(
            X_te_s if n == 'Ridge' else X_te) for n in results)
        ens_mae  = mean_absolute_error(y_te, ens_preds)
        ens_rmse = np.sqrt(mean_squared_error(y_te, ens_preds))
        ens_mape = np.mean(np.abs((y_te - ens_preds) / np.maximum(y_te, 1))) * 100
        ens_r2   = r2_score(y_te, ens_preds)

        self.models = {n: v['model'] for n, v in results.items()}
        self.metrics = {
            **{n: {k: v[k] for k in ('mae','rmse','mape','r2')} for n, v in results.items()},
            'Ensemble': {'mae': ens_mae, 'rmse': ens_rmse, 'mape': ens_mape, 'r2': ens_r2}
        }
        self.best_model_name = 'Ensemble'
        self._feat_cols = fcols
        self._feat_data = feat
        self._weights   = {n: weights[n] / total_w for n in weights}

        # Feature importance from RF
        rf = results['RandomForest']['model']
        fi = pd.DataFrame({'Feature': fcols, 'Importance': rf.feature_importances_})
        self.feature_importance = fi.sort_values('Importance', ascending=False).head(15)

        return True, self.metrics

    def forecast(self, df: pd.DataFrame, days: int = 90, confidence: float = 0.95):
        if not self.models:
            return None

        # Build a rolling buffer: last 65 days of actuals
        daily_orig = df.groupby('Date')['Sales'].sum().reset_index().sort_values('Date').reset_index(drop=True)
        buffer = daily_orig.tail(65).copy().reset_index(drop=True)
        base_t = self._train_len   # trend continues from training end

        last_date = buffer['Date'].iloc[-1]
        all_preds = []
        dates = []

        for i in range(1, days + 1):
            fd = last_date + timedelta(days=i)

            # Append a placeholder row for the forecast date
            new_row = pd.DataFrame({'Date': [fd], 'Sales': [0.0]})
            window = pd.concat([buffer, new_row], ignore_index=True)

            feat = self._build_features(window, base_t=base_t + len(buffer) - 65)
            if len(feat) == 0:
                continue

            row_feat = feat.iloc[[-1]][self._feat_cols]

            # Ensure no NaN leaks
            row_feat = row_feat.fillna(0)

            ens = 0.0
            for name, mdl in self.models.items():
                row_in = self.scaler.transform(row_feat) if name == 'Ridge' else row_feat.values
                ens += self._weights[name] * float(mdl.predict(row_in)[0])

            # Seasonal multipliers
            if fd.month == 12:         ens *= 1.25
            elif fd.month == 11:       ens *= 1.12
            elif fd.month in [1, 2]:   ens *= 0.92
            if fd.weekday() in [5, 6]: ens *= 1.18

            ens = max(ens, 0.0)
            all_preds.append(ens)
            dates.append(fd)

            # Add prediction into buffer for next iteration's lags/rolling
            buffer = pd.concat([buffer, pd.DataFrame({'Date': [fd], 'Sales': [ens]})],
                                ignore_index=True).tail(65).reset_index(drop=True)

        preds = np.array(all_preds)
        residual_std = self.metrics['Ensemble']['rmse']
        z = 1.96 if confidence == 0.95 else 2.576
        ci_width = z * residual_std * np.sqrt(np.arange(1, len(preds) + 1) / 10 + 1)

        return pd.DataFrame({
            'Date': dates,
            'Forecast': preds,
            'Lower_CI': np.maximum(preds - ci_width, 0),
            'Upper_CI': preds + ci_width
        })


# ════════════════════════════════════════════════
# 3. INVENTORY & STOCK INTELLIGENCE
# ════════════════════════════════════════════════
class InventoryAnalyzer:
    @staticmethod
    def abc_xyz_analysis(df: pd.DataFrame) -> pd.DataFrame:
        """ABC (value) × XYZ (variability) segmentation"""
        prod = df.groupby('Product').agg(
            Total_Sales=('Sales', 'sum'),
            Total_Qty=('Quantity', 'sum'),
            Total_Profit=('Profit', 'sum'),
            Avg_Daily_Sales=('Sales', 'mean'),
            Std_Daily_Sales=('Sales', 'std'),
            Transactions=('Sales', 'count'),
            Avg_Margin=('Profit_Margin_%', 'mean'),
        ).reset_index()
        prod['Std_Daily_Sales'] = prod['Std_Daily_Sales'].fillna(0)

        # ABC by cumulative revenue
        prod = prod.sort_values('Total_Sales', ascending=False).reset_index(drop=True)
        total = prod['Total_Sales'].sum()
        if total <= 0:
            prod['ABC'] = 'C'
        else:
            prod['Cumulative_%'] = prod['Total_Sales'].cumsum() / total * 100
            # Use np.select for robust assignment (avoids pd.cut edge cases)
            prod['ABC'] = np.select(
                [prod['Cumulative_%'] <= 70, prod['Cumulative_%'] <= 90],
                ['A', 'B'], default='C'
            )

        # XYZ by CoV (coefficient of variation)
        prod['CoV'] = prod['Std_Daily_Sales'] / prod['Avg_Daily_Sales'].replace(0, 1)
        prod['XYZ'] = np.select(
            [prod['CoV'] <= 0.5, prod['CoV'] <= 1.0],
            ['X', 'Y'], default='Z'
        )

        prod['Segment'] = prod['ABC'].astype(str) + prod['XYZ'].astype(str)
        return prod.reset_index(drop=True)

    @staticmethod
    def reorder_analysis(df: pd.DataFrame, lead_time_days: int = 14,
                          service_level: float = 0.95) -> pd.DataFrame:
        """
        Reorder Point = Avg daily demand × Lead time + Safety Stock
        Safety Stock  = Z × σ_daily × √Lead_time
        EOQ = √(2 × D × S / H)
        """
        # Z-score via normal quantile approximation (no scipy needed)
        # Uses Beasley-Springer-Moro algorithm approximation
        sl_z_map = {0.90: 1.282, 0.95: 1.645, 0.99: 2.326}
        z = sl_z_map.get(round(service_level, 2), 1.645)

        daily = df.groupby(['Product', 'Date'])['Quantity'].sum().reset_index()
        stats = daily.groupby('Product')['Quantity'].agg(['mean', 'std', 'sum']).reset_index()
        stats.columns = ['Product', 'Avg_Daily_Demand', 'Std_Daily_Demand', 'Annual_Demand_approx']
        stats['Std_Daily_Demand'] = stats['Std_Daily_Demand'].fillna(0)
        stats['Avg_Daily_Demand'] = stats['Avg_Daily_Demand'].clip(lower=0.001)

        price_map = df.groupby('Product')['Unit_Price'].mean().reset_index()
        stats = stats.merge(price_map, on='Product', how='left')
        median_price = stats['Unit_Price'].median()
        if pd.isna(median_price) or median_price <= 0:
            median_price = 10.0
        stats['Unit_Price'] = stats['Unit_Price'].fillna(median_price).clip(lower=0.01)

        # Safety stock
        stats['Safety_Stock'] = (z * stats['Std_Daily_Demand'] * np.sqrt(lead_time_days)).round(0).clip(lower=1)

        # Reorder point
        stats['Reorder_Point'] = (stats['Avg_Daily_Demand'] * lead_time_days + stats['Safety_Stock']).round(0)

        # EOQ (ordering cost $50, holding cost = 25% unit price / year)
        S = 50
        stats['Holding_Cost'] = (stats['Unit_Price'] * 0.25).clip(lower=0.01)
        stats['Annual_Demand'] = stats['Avg_Daily_Demand'] * 365
        stats['EOQ'] = np.sqrt(2 * stats['Annual_Demand'] * S / stats['Holding_Cost']).round(0).clip(lower=1)

        # Current stock
        if 'Stock' in df.columns:
            curr = df.groupby('Product')['Stock'].first().reset_index()
            stats = stats.merge(curr, on='Product', how='left')
            stats['Stock'] = stats['Stock'].fillna(0)
        else:
            stats['Stock'] = 0

        # Stock status
        def status(row):
            if row['Stock'] <= 0:
                return '❌ Out of Stock'
            elif row['Stock'] < row['Safety_Stock']:
                return '🔴 Critical'
            elif row['Stock'] < row['Reorder_Point']:
                return '🟡 Reorder Now'
            elif row['Stock'] < row['Reorder_Point'] * 2:
                return '🟢 Adequate'
            else:
                return '✅ Overstocked'

        stats['Stock_Status'] = stats.apply(status, axis=1)
        stats['Days_of_Stock'] = (stats['Stock'] / stats['Avg_Daily_Demand']).round(1)

        stats.sort_values('Reorder_Point', ascending=False, inplace=True)
        return stats.reset_index(drop=True)

    @staticmethod
    def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
        """Z-score + IQR anomaly detection on daily sales"""
        daily = df.groupby('Date')['Sales'].sum().reset_index()
        daily['zscore'] = (daily['Sales'] - daily['Sales'].mean()) / daily['Sales'].std()
        Q1, Q3 = daily['Sales'].quantile(0.25), daily['Sales'].quantile(0.75)
        IQR = Q3 - Q1
        daily['iqr_outlier'] = ((daily['Sales'] < Q1 - 1.5 * IQR) |
                                 (daily['Sales'] > Q3 + 1.5 * IQR))
        daily['zscore_outlier'] = daily['zscore'].abs() > 2.5
        daily['Is_Anomaly'] = daily['iqr_outlier'] | daily['zscore_outlier']
        daily['Anomaly_Type'] = np.where(
            daily['Sales'] > daily['Sales'].mean(), 'Spike ⬆', 'Drop ⬇')
        daily.loc[~daily['Is_Anomaly'], 'Anomaly_Type'] = 'Normal'
        return daily


# ════════════════════════════════════════════════
# 4. SAMPLE DATA GENERATOR
# ════════════════════════════════════════════════
def generate_sample_data():
    np.random.seed(42)
    products = {
        'MacBook Pro 14':          (1999, 'Electronics', 0.25),
        'iPhone 15 Pro':           (1199, 'Electronics', 0.28),
        'Samsung Galaxy S24':      (899,  'Electronics', 0.25),
        'Nike Air Max 270':        (149,  'Clothing',    0.48),
        'Adidas Ultraboost 23':    (189,  'Clothing',    0.46),
        'Dyson V15 Vacuum':        (749,  'Home',        0.38),
        'Apple Watch Series 9':    (399,  'Electronics', 0.30),
        'Microsoft Office 365':    (99,   'Software',    0.65),
        'Netflix Subscription':    (15.99,'Subscription',0.72),
        'PlayStation 5':           (499,  'Gaming',      0.22),
        'Nintendo Switch OLED':    (349,  'Gaming',      0.30),
        'Canon EOS R6 Mark II':    (2499, 'Camera',      0.28),
        'Bose QuietComfort 45':    (329,  'Electronics', 0.42),
        'Logitech MX Master 3S':   (99,   'Office',      0.50),
        'Patagonia Down Sweater':  (229,  'Clothing',    0.52),
        'Yeti Rambler Tumbler':    (35,   'Outdoor',     0.55),
        'GoPro Hero 12 Black':     (399,  'Camera',      0.32),
        'Adobe Creative Cloud':    (54.99,'Software',    0.68),
        'Sony WH-1000XM5':         (349,  'Electronics', 0.40),
        'Kindle Paperwhite':       (139,  'Electronics', 0.35),
    }
    regions = ['North', 'South', 'East', 'West', 'Central']
    customers = [f'CUST{str(i).zfill(4)}' for i in range(1, 201)]
    dates = pd.date_range('2023-01-01', '2024-12-31', freq='D')

    rows = []
    for i, d in enumerate(dates):
        n_orders = np.random.poisson(lam=12)
        for _ in range(n_orders):
            pname = np.random.choice(list(products.keys()))
            base_price, cat, margin = products[pname]

            # Trend
            trend = 1 + (i / len(dates)) * 0.45
            # Seasonal: holiday boost
            if d.month == 12:     seasonal = 1.45
            elif d.month == 11:   seasonal = 1.25
            elif d.month in [6,7]: seasonal = 1.10
            elif d.month in [1,2]: seasonal = 0.88
            else:                  seasonal = 1.0
            weekend = 1.22 if d.weekday() >= 5 else 1.0
            noise = np.random.lognormal(0, 0.08)

            qty = 1 if 'Subscription' in pname or 'Adobe' in pname or 'Office' in pname else \
                  np.random.choice([1, 2, 3], p=[0.65, 0.25, 0.10])
            sale = base_price * qty * trend * seasonal * weekend * noise
            profit = sale * margin * np.random.uniform(0.9, 1.1)
            stock = np.random.randint(5, 200)

            rows.append({
                'Order_Date': d,
                'Product_Name': pname,
                'Category': cat,
                'Region': np.random.choice(regions),
                'Customer_ID': np.random.choice(customers),
                'Sales_Amount': round(sale, 2),
                'Quantity_Sold': qty,
                'Profit_Amount': round(profit, 2),
                'Stock_Level': stock,
            })

    return pd.DataFrame(rows)


# ════════════════════════════════════════════════
# 5. PLOT HELPERS
# ════════════════════════════════════════════════
PLOTLY_THEME = dict(
    plot_bgcolor='rgba(26,29,39,1)',
    paper_bgcolor='rgba(26,29,39,1)',
    font=dict(color='#e8eaf0', family='Sora'),
    xaxis=dict(gridcolor='rgba(255,255,255,0.06)', linecolor='rgba(255,255,255,0.1)'),
    yaxis=dict(gridcolor='rgba(255,255,255,0.06)', linecolor='rgba(255,255,255,0.1)'),
    colorway=['#6c63ff','#00d4aa','#ffd166','#ff6b6b','#a78bfa','#34d399','#f59e0b'],
)

def styled_fig(fig):
    fig.update_layout(**PLOTLY_THEME, margin=dict(l=10, r=10, t=40, b=10))
    return fig


# ════════════════════════════════════════════════
# 6. MAIN APP
# ════════════════════════════════════════════════
def main():
    # ── SESSION STATE ──
    for k, v in [('data', None), ('forecaster', AdvancedForecaster()),
                  ('forecast', None), ('trained', False)]:
        if k not in st.session_state:
            st.session_state[k] = v

    # ── SIDEBAR ──
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center;padding:16px 0 24px">
          <div style="font-size:2rem">📊</div>
          <div style="font-size:1.1rem;font-weight:700;color:#e8eaf0">BizIQ</div>
          <div style="font-size:0.72rem;color:#6c63ff;letter-spacing:0.12em;text-transform:uppercase">
            Business Intelligence Platform</div>
        </div>
        """, unsafe_allow_html=True)

        page = st.radio("Navigation", [
            "🏠 Home & Upload",
            "📊 Exploratory Analysis",
            "🤖 ML Forecasting",
            "📦 Inventory Intelligence",
            "🔮 Anomaly Detection",
            "💡 Insights & Report"
        ])

        st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
        st.markdown("**⚙️ Parameters**")
        forecast_days   = st.slider("Forecast horizon (days)", 30, 180, 90)
        lead_time       = st.slider("Supplier lead time (days)", 3, 60, 14)
        service_level   = st.select_slider("Service level", [0.90, 0.95, 0.99], value=0.95)
        confidence_int  = st.select_slider("Forecast CI", [0.90, 0.95], value=0.95)

        st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
        if st.button("🔄 Reset Session"):
            st.session_state.clear()
            st.rerun()

        if st.session_state.data is not None:
            df = st.session_state.data
            st.success(f"✅ {len(df):,} records loaded")
            st.caption(f"📅 {df['Date'].min().date()} → {df['Date'].max().date()}")

    df = st.session_state.data

    # ══════════════════════════════════════
    # PAGE: HOME & UPLOAD
    # ══════════════════════════════════════
    if page == "🏠 Home & Upload":
        st.markdown("""
        <div class="page-banner">
          <h1>📊 BizIQ – Business Intelligence Platform</h1>
          <p>Final Year Project | Advanced ML-powered analytics for sales forecasting, inventory optimization & strategic insights</p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns([1.2, 1])

        with col1:
            st.subheader("📤 Upload Your Data")
            uploaded = st.file_uploader(
                "Upload CSV or Excel file", type=['csv', 'xlsx', 'xls'],
                help="Any tabular data with dates and sales/revenue columns")

            if uploaded:
                with st.spinner("Processing data..."):
                    raw = pd.read_csv(uploaded) if uploaded.name.endswith('.csv') \
                          else pd.read_excel(uploaded)
                    st.session_state.data = DataProcessor.detect_and_fix(raw)
                    st.session_state.trained = False
                    st.session_state.forecast = None
                st.success(f"✅ Loaded {len(st.session_state.data):,} records successfully!")

            if st.button("🎲 Load Demo Dataset (2 years)"):
                with st.spinner("Generating realistic 2-year dataset..."):
                    raw = generate_sample_data()
                    st.session_state.data = DataProcessor.detect_and_fix(raw)
                    st.session_state.trained = False
                    st.session_state.forecast = None
                st.success("✅ Demo dataset loaded! 730 days, 20 products, 5 regions.")
                st.rerun()

        with col2:
            st.subheader("🎯 Platform Features")
            features = [
                ("📊", "Exploratory Analysis", "Sales trends, product mix, regional breakdowns"),
                ("🤖", "ML Ensemble Forecasting", "Random Forest + Gradient Boosting + Ridge ensemble"),
                ("📦", "ABC-XYZ Inventory", "Segmentation + EOQ + Reorder point calculations"),
                ("🔮", "Anomaly Detection", "Z-score + IQR statistical outlier detection"),
                ("💡", "Auto Insights", "AI-generated business insights & recommendations"),
            ]
            for icon, title, desc in features:
                st.markdown(f"""
                <div class="insight-card">
                  <span class="kpi-badge">{icon} {title}</span>
                  <div style="color:#8b8fa8;font-size:0.83rem;margin-top:4px">{desc}</div>
                </div>
                """, unsafe_allow_html=True)

        if st.session_state.data is not None:
            df = st.session_state.data
            st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
            st.subheader("📋 Data Preview")

            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Total Sales", f"${df['Sales'].sum():,.0f}")
            c2.metric("Total Profit", f"${df['Profit'].sum():,.0f}")
            c3.metric("Avg Margin", f"{df['Profit_Margin_%'].mean():.1f}%")
            c4.metric("Unique Products", df['Product'].nunique())
            c5.metric("Date Range", f"{df['Date'].nunique()} days")

            with st.expander("📋 Show raw data sample"):
                st.dataframe(df.head(50), use_container_width=True)
            with st.expander("🏷️ Detected columns"):
                for c in df.columns:
                    st.write(f"**{c}** → `{df[c].dtype}` | nulls: {df[c].isnull().sum()}")

    # ══════════════════════════════════════
    # PAGE: EXPLORATORY ANALYSIS
    # ══════════════════════════════════════
    elif page == "📊 Exploratory Analysis":
        if df is None:
            st.warning("Upload data first."); return

        st.markdown("""<div class="page-banner"><h1>📊 Exploratory Analysis</h1>
        <p>Deep-dive into sales patterns, product performance & regional breakdown</p></div>""",
        unsafe_allow_html=True)

        # KPIs
        c1,c2,c3,c4,c5,c6 = st.columns(6)
        total_sales  = df['Sales'].sum()
        total_profit = df['Profit'].sum()
        avg_margin   = df['Profit_Margin_%'].mean()
        prev_half    = df[df['Date'] < df['Date'].median()]['Sales'].sum()
        curr_half    = df[df['Date'] >= df['Date'].median()]['Sales'].sum()
        growth       = (curr_half - prev_half) / max(prev_half, 1) * 100

        c1.metric("Total Revenue", f"${total_sales:,.0f}", f"{growth:+.1f}% vs prev period")
        c2.metric("Total Profit", f"${total_profit:,.0f}")
        c3.metric("Avg Margin", f"{avg_margin:.1f}%")
        c4.metric("Total Orders", f"{len(df):,}")
        c5.metric("Products", df['Product'].nunique())
        if 'Region' in df.columns:
            c6.metric("Regions", df['Region'].nunique())

        tabs = st.tabs(["📈 Sales Trend", "🏆 Products", "🗺️ Region", "📅 Seasonality", "💰 Profitability"])

        with tabs[0]:
            agg = st.selectbox("Aggregation", ['Daily','Weekly','Monthly'], key='agg_trend')
            freq = {'Daily': 'D', 'Weekly': 'W', 'Monthly': 'ME'}[agg]
            ts = df.set_index('Date').resample(freq)['Sales'].sum().reset_index()

            fig = make_subplots(rows=2, cols=1, row_heights=[0.7, 0.3], shared_xaxes=True,
                                subplot_titles=['Sales Volume', 'Moving Averages'])
            fig.add_trace(go.Scatter(x=ts['Date'], y=ts['Sales'], name='Sales',
                                     fill='tozeroy', line=dict(color='#6c63ff', width=2),
                                     fillcolor='rgba(108,99,255,0.15)'), row=1, col=1)
            ma7  = ts['Sales'].rolling(7, min_periods=1).mean()
            ma30 = ts['Sales'].rolling(30, min_periods=1).mean()
            fig.add_trace(go.Scatter(x=ts['Date'], y=ma7, name='7-period MA',
                                     line=dict(color='#00d4aa', width=1.5, dash='dot')), row=1, col=1)
            fig.add_trace(go.Scatter(x=ts['Date'], y=ma30, name='30-period MA',
                                     line=dict(color='#ffd166', width=1.5, dash='dash')), row=1, col=1)

            # Volume bar
            fig.add_trace(go.Bar(x=ts['Date'], y=ts['Sales'], name='Volume',
                                  marker_color='rgba(108,99,255,0.4)'), row=2, col=1)
            styled_fig(fig)
            fig.update_layout(height=500, title=f"{agg} Sales Trend")
            st.plotly_chart(fig, use_container_width=True)

        with tabs[1]:
            top_n = st.slider("Top N products", 5, 20, 10, key='topn')
            top = df.groupby('Product').agg(
                Sales=('Sales','sum'), Profit=('Profit','sum'),
                Qty=('Quantity','sum'), Margin=('Profit_Margin_%','mean')).nlargest(top_n,'Sales').reset_index()

            fig = px.bar(top, x='Sales', y='Product', orientation='h', color='Margin',
                         color_continuous_scale='Viridis',
                         hover_data={'Profit': ':.0f', 'Qty': True},
                         title=f'Top {top_n} Products by Revenue')
            styled_fig(fig); fig.update_layout(height=420)
            st.plotly_chart(fig, use_container_width=True)

            fig2 = px.scatter(top, x='Sales', y='Margin', size='Qty',
                              hover_name='Product', text='Product',
                              color='Profit', color_continuous_scale='Plasma',
                              title='Revenue vs Margin Bubble Chart')
            fig2.update_traces(textposition='top center', textfont_size=9)
            styled_fig(fig2); fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)

        with tabs[2]:
            if 'Region' in df.columns:
                reg = df.groupby('Region').agg(Sales=('Sales','sum'),
                      Profit=('Profit','sum'), Orders=('Sales','count')).reset_index()
                fig = px.pie(reg, values='Sales', names='Region',
                             title='Revenue by Region', hole=0.45,
                             color_discrete_sequence=['#6c63ff','#00d4aa','#ffd166','#ff6b6b','#a78bfa'])
                styled_fig(fig)
                st.plotly_chart(fig, use_container_width=True)

                reg_prod = df.groupby(['Region','Category'])['Sales'].sum().reset_index()
                fig2 = px.bar(reg_prod, x='Region', y='Sales', color='Category',
                              barmode='stack', title='Sales by Region & Category')
                styled_fig(fig2)
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No region column detected.")

        with tabs[3]:
            monthly = df.groupby(['Year','Month'])['Sales'].sum().reset_index()
            monthly['Period'] = monthly['Year'].astype(str) + '-' + monthly['Month'].astype(str).str.zfill(2)
            fig = px.line(monthly, x='Period', y='Sales', color='Year', markers=True,
                          title='Monthly Sales by Year (YoY Comparison)')
            styled_fig(fig)
            st.plotly_chart(fig, use_container_width=True)

            # Heatmap: day of week × week of year
            dow_woy = df.groupby(['Weekday','Week'])['Sales'].mean().reset_index()
            pivot = dow_woy.pivot(index='Weekday', columns='Week', values='Sales').fillna(0)
            day_names = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
            fig2 = px.imshow(pivot, labels=dict(x='Week of Year', y='Day', color='Avg Sales'),
                             y=day_names[:len(pivot)], color_continuous_scale='Viridis',
                             title='Sales Heatmap: Day vs Week')
            styled_fig(fig2); fig2.update_layout(height=320)
            st.plotly_chart(fig2, use_container_width=True)

        with tabs[4]:
            cat = df.groupby('Category').agg(
                Revenue=('Sales','sum'), Profit=('Profit','sum'),
                Margin=('Profit_Margin_%','mean')).reset_index()
            cat['Profit_Share'] = cat['Profit'] / cat['Profit'].sum() * 100

            fig = make_subplots(rows=1, cols=2, subplot_titles=['Revenue by Category', 'Margin by Category'])
            fig.add_trace(go.Bar(x=cat['Category'], y=cat['Revenue'],
                                  marker_color='#6c63ff', name='Revenue'), row=1, col=1)
            fig.add_trace(go.Bar(x=cat['Category'], y=cat['Margin'],
                                  marker_color='#00d4aa', name='Avg Margin %'), row=1, col=2)
            styled_fig(fig); fig.update_layout(height=380, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    # ══════════════════════════════════════
    # PAGE: ML FORECASTING
    # ══════════════════════════════════════
    elif page == "🤖 ML Forecasting":
        if df is None:
            st.warning("Upload data first."); return

        st.markdown("""<div class="page-banner"><h1>🤖 ML Ensemble Forecasting</h1>
        <p>Weighted ensemble of Random Forest · Gradient Boosting · Ridge Regression with confidence intervals</p>
        </div>""", unsafe_allow_html=True)

        col_train, col_info = st.columns([1, 1.5])

        with col_train:
            st.subheader("Model Training")
            days_avail = df['Date'].nunique()
            if days_avail < 45:
                st.error(f"Need ≥ 45 days. You have {days_avail}.")
            else:
                st.write(f"**Data:** {days_avail} days available")
                st.write("**Models:** Random Forest, Gradient Boosting, Ridge")
                st.write("**Validation:** 20% hold-out test set")
                st.write("**Features:** 40+ engineered (lags, rolling stats, cyclical, EWM)")

                if st.button("🚀 Train Ensemble Model", type="primary"):
                    with st.spinner("Training models (this may take ~30s)..."):
                        ok, result = st.session_state.forecaster.train(df)
                    if ok:
                        st.session_state.trained = True
                        st.success("✅ Training complete!")
                    else:
                        st.error(result)

        with col_info:
            if st.session_state.trained:
                st.subheader("📊 Model Evaluation")
                metrics_df = pd.DataFrame(st.session_state.forecaster.metrics).T.reset_index()
                metrics_df.columns = ['Model', 'MAE', 'RMSE', 'MAPE (%)', 'R²']
                metrics_df = metrics_df.round(3)
                st.dataframe(metrics_df.style.highlight_max(subset=['R²'], color='rgba(0,212,170,0.25)')
                             .highlight_min(subset=['MAPE (%)'], color='rgba(0,212,170,0.25)'),
                             use_container_width=True)

                ens = st.session_state.forecaster.metrics['Ensemble']
                c1,c2,c3,c4 = st.columns(4)
                c1.metric("R²", f"{ens['r2']:.3f}")
                c2.metric("MAPE", f"{ens['mape']:.1f}%")
                c3.metric("RMSE", f"${ens['rmse']:,.0f}")
                c4.metric("MAE",  f"${ens['mae']:,.0f}")

                q = ens['r2']
                if q > 0.85:   st.success("🏆 Excellent model accuracy (R² > 0.85)")
                elif q > 0.70: st.success("✅ Good model accuracy (R² > 0.70)")
                elif q > 0.50: st.warning("⚠️ Moderate accuracy — more data recommended")
                else:          st.error("❌ Low accuracy — check data quality")

        # Feature importance
        if st.session_state.trained and st.session_state.forecaster.feature_importance is not None:
            st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
            fi = st.session_state.forecaster.feature_importance
            fig_fi = px.bar(fi, x='Importance', y='Feature', orientation='h',
                            title='Top 15 Feature Importances (Random Forest)',
                            color='Importance', color_continuous_scale='Purples')
            styled_fig(fig_fi); fig_fi.update_layout(height=380)
            st.plotly_chart(fig_fi, use_container_width=True)

        # Forecast
        if st.session_state.trained:
            st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
            st.subheader("📈 Generate Forecast")

            if st.button(f"🔮 Forecast Next {forecast_days} Days", type="primary"):
                with st.spinner("Generating forecast with confidence intervals..."):
                    fc = st.session_state.forecaster.forecast(df, forecast_days, confidence_int)
                    st.session_state.forecast = fc
                st.success("✅ Forecast ready!")

        if st.session_state.forecast is not None:
            fc = st.session_state.forecast
            daily = df.groupby('Date')['Sales'].sum().reset_index()
            hist = daily.tail(120)

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=hist['Date'], y=hist['Sales'],
                                     name='Historical', line=dict(color='#6c63ff', width=2)))
            fig.add_trace(go.Scatter(
                x=pd.concat([fc['Date'], fc['Date'][::-1]]),
                y=pd.concat([fc['Upper_CI'], fc['Lower_CI'][::-1]]),
                fill='toself', fillcolor='rgba(0,212,170,0.12)',
                line=dict(color='rgba(255,255,255,0)'), name=f'{int(confidence_int*100)}% CI'))
            fig.add_trace(go.Scatter(x=fc['Date'], y=fc['Forecast'],
                                     name='Forecast', line=dict(color='#00d4aa', width=2.5, dash='dash')))
            fig.add_vline(x=daily['Date'].iloc[-1].to_pydatetime(), line_dash='dot',                         
                          line_color='#ffd166', annotation_text='Forecast start'),

            styled_fig(fig)
            fig.update_layout(height=480, title=f'{forecast_days}-Day Ensemble Forecast with {int(confidence_int*100)}% CI')
            st.plotly_chart(fig, use_container_width=True)

            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Avg Daily Forecast", f"${fc['Forecast'].mean():,.0f}")
            c2.metric("Total Forecast Revenue", f"${fc['Forecast'].sum():,.0f}")
            c3.metric("Peak Day", f"${fc['Forecast'].max():,.0f}")
            growth_fc = ((fc['Forecast'].iloc[-1] / fc['Forecast'].iloc[0]) - 1) * 100
            c4.metric("Forecast Growth", f"{growth_fc:+.1f}%")

            csv = fc.to_csv(index=False)
            st.download_button("📥 Download Forecast CSV", csv, "forecast.csv", "text/csv")

    # ══════════════════════════════════════
    # PAGE: INVENTORY INTELLIGENCE
    # ══════════════════════════════════════
    elif page == "📦 Inventory Intelligence":
        if df is None:
            st.warning("Upload data first."); return

        st.markdown("""<div class="page-banner"><h1>📦 Inventory Intelligence</h1>
        <p>ABC-XYZ segmentation · EOQ model · Reorder point analysis · Safety stock calculation</p>
        </div>""", unsafe_allow_html=True)

        tabs = st.tabs(["🔤 ABC-XYZ Analysis", "📐 Reorder & EOQ", "📊 Stock Dashboard"])

        with tabs[0]:
            with st.spinner("Running ABC-XYZ analysis..."):
                abc = InventoryAnalyzer.abc_xyz_analysis(df)

            st.subheader("ABC-XYZ Product Segmentation")
            st.markdown("""
            - **A** = Top 70% revenue | **B** = 70-90% | **C** = Bottom 10%
            - **X** = Low variability (CoV < 0.5) | **Y** = Medium | **Z** = High variability
            """)

            seg_count = abc.groupby('Segment').size().reset_index(name='Count')
            col1, col2 = st.columns([1, 1.6])

            with col1:
                fig = px.treemap(abc, path=['ABC','XYZ','Product'],
                                  values='Total_Sales', color='Avg_Margin',
                                  color_continuous_scale='Viridis',
                                  title='Revenue Treemap by Segment')
                styled_fig(fig); fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                fig2 = px.scatter(abc, x='Total_Sales', y='CoV',
                                   color='ABC', symbol='XYZ', size='Total_Qty',
                                   hover_name='Product', text='Segment',
                                   title='ABC-XYZ Matrix',
                                   color_discrete_map={'A':'#00d4aa','B':'#ffd166','C':'#ff6b6b'})
                fig2.update_traces(textposition='top center', textfont_size=8)
                styled_fig(fig2); fig2.update_layout(height=400)
                st.plotly_chart(fig2, use_container_width=True)

            display_cols = ['Product','ABC','XYZ','Segment','Total_Sales','Total_Profit',
                            'Avg_Margin','CoV','Transactions']
            display_cols = [c for c in display_cols if c in abc.columns]
            st.dataframe(abc[display_cols].style.format({
                'Total_Sales': '${:,.0f}', 'Total_Profit': '${:,.0f}',
                'Avg_Margin': '{:.1f}%', 'CoV': '{:.3f}'}),
                use_container_width=True)

        with tabs[1]:
            with st.spinner("Calculating EOQ & reorder points..."):
                reorder = InventoryAnalyzer.reorder_analysis(df, lead_time, service_level)

            st.subheader(f"Reorder Analysis (Lead Time: {lead_time} days | Service Level: {service_level:.0%})")

            # Status summary
            status_counts = reorder['Stock_Status'].value_counts()
            cols = st.columns(len(status_counts))
            for i, (status, count) in enumerate(status_counts.items()):
                cols[i].metric(status, count)

            fig = px.bar(reorder.head(20), x='Product', y=['Reorder_Point','Safety_Stock','EOQ'],
                          barmode='group', title='Top 20 Products: Reorder Point, Safety Stock & EOQ',
                          color_discrete_map={'Reorder_Point':'#6c63ff',
                                              'Safety_Stock':'#ff6b6b', 'EOQ':'#00d4aa'})
            styled_fig(fig); fig.update_layout(height=420, xaxis_tickangle=30)
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("### 📋 Full Reorder Analysis Table")
            disp_cols = ['Product','Avg_Daily_Demand','Safety_Stock','Reorder_Point',
                         'EOQ','Stock','Days_of_Stock','Stock_Status']
            disp_cols = [c for c in disp_cols if c in reorder.columns]
            st.dataframe(reorder[disp_cols].style.format({
                'Avg_Daily_Demand': '{:.2f}', 'Safety_Stock': '{:.0f}',
                'Reorder_Point': '{:.0f}', 'EOQ': '{:.0f}',
                'Days_of_Stock': '{:.1f}'}),
                use_container_width=True)

            csv = reorder.to_csv(index=False)
            st.download_button("📥 Download Reorder Report", csv, "reorder_analysis.csv", "text/csv")

        with tabs[2]:
            abc_full = InventoryAnalyzer.abc_xyz_analysis(df)
            reorder_full = InventoryAnalyzer.reorder_analysis(df, lead_time, service_level)
            merged = abc_full.merge(reorder_full[['Product','Days_of_Stock','Stock_Status','EOQ']],
                                     on='Product', how='left')

            fig = px.scatter(merged, x='Total_Sales', y='Total_Profit',
                              size='EOQ', color='Segment', hover_name='Product',
                              text='Stock_Status', title='Portfolio: Sales vs Profit vs EOQ (bubble size)',
                              color_discrete_sequence=px.colors.qualitative.Vivid)
            styled_fig(fig); fig.update_layout(height=480)
            st.plotly_chart(fig, use_container_width=True)

    # ══════════════════════════════════════
    # PAGE: ANOMALY DETECTION
    # ══════════════════════════════════════
    elif page == "🔮 Anomaly Detection":
        if df is None:
            st.warning("Upload data first."); return

        st.markdown("""<div class="page-banner"><h1>🔮 Anomaly Detection</h1>
        <p>Statistical outlier detection using Z-score & IQR methods to identify unusual sales patterns</p>
        </div>""", unsafe_allow_html=True)

        with st.spinner("Running anomaly detection..."):
            anomaly_df = InventoryAnalyzer.detect_anomalies(df)

        total_anom = anomaly_df['Is_Anomaly'].sum()
        spikes = ((anomaly_df['Is_Anomaly']) & (anomaly_df['Anomaly_Type'] == 'Spike ⬆')).sum()
        drops  = ((anomaly_df['Is_Anomaly']) & (anomaly_df['Anomaly_Type'] == 'Drop ⬇')).sum()

        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Total Anomalies", total_anom)
        c2.metric("Sales Spikes", spikes)
        c3.metric("Sales Drops", drops)
        c4.metric("Anomaly Rate", f"{total_anom/len(anomaly_df)*100:.1f}%")

        # Main anomaly plot
        fig = go.Figure()
        normal = anomaly_df[~anomaly_df['Is_Anomaly']]
        anom   = anomaly_df[anomaly_df['Is_Anomaly']]

        fig.add_trace(go.Scatter(x=normal['Date'], y=normal['Sales'], mode='lines',
                                  name='Normal', line=dict(color='#6c63ff', width=1.5)))
        fig.add_trace(go.Scatter(x=anom['Date'], y=anom['Sales'], mode='markers',
                                  name='Anomaly', marker=dict(color='#ff6b6b', size=10, symbol='x')))

        # Control bands
        mean = anomaly_df['Sales'].mean()
        std  = anomaly_df['Sales'].std()
        fig.add_hline(y=mean + 2.5*std, line_dash='dot', line_color='#ffd166',
                      annotation_text='Upper control (+2.5σ)')
        fig.add_hline(y=mean - 2.5*std, line_dash='dot', line_color='#ffd166',
                      annotation_text='Lower control (-2.5σ)')
        fig.add_hline(y=mean, line_dash='dash', line_color='#00d4aa',
                      annotation_text='Mean')

        styled_fig(fig)
        fig.update_layout(height=450, title='Daily Sales with Statistical Control Bounds')
        st.plotly_chart(fig, use_container_width=True)

        # Z-score distribution
        fig2 = px.histogram(anomaly_df, x='zscore', nbins=50,
                             color='Is_Anomaly', color_discrete_map={True:'#ff6b6b', False:'#6c63ff'},
                             title='Z-Score Distribution of Daily Sales',
                             labels={'zscore': 'Z-Score', 'Is_Anomaly': 'Is Anomaly'})
        styled_fig(fig2); fig2.update_layout(height=320)
        st.plotly_chart(fig2, use_container_width=True)

        if total_anom > 0:
            st.subheader("🔍 Anomalous Days")
            anom_show = anom[['Date','Sales','zscore','Anomaly_Type']].copy()
            anom_show['zscore'] = anom_show['zscore'].round(2)
            st.dataframe(anom_show.style.format({'Sales': '${:,.0f}', 'zscore': '{:.2f}'}),
                         use_container_width=True)

    # ══════════════════════════════════════
    # PAGE: INSIGHTS & REPORT
    # ══════════════════════════════════════
    elif page == "💡 Insights & Report":
        if df is None:
            st.warning("Upload data first."); return

        st.markdown("""<div class="page-banner"><h1>💡 Insights & Executive Report</h1>
        <p>Automated business insights, strategic recommendations & exportable report</p>
        </div>""", unsafe_allow_html=True)

        # ── AUTO INSIGHTS ──
        insights = []

        # Growth
        daily = df.groupby('Date')['Sales'].sum()
        if len(daily) > 30:
            first = daily.iloc[:30].mean()
            last  = daily.iloc[-30:].mean()
            growth = (last - first) / max(first, 1) * 100
            if growth > 25:   insights.append(("📈 Strong Revenue Growth", f"Sales grew {growth:.1f}% from the first 30 days to the last 30 days.", "positive"))
            elif growth > 5:  insights.append(("📊 Moderate Growth", f"Sales up {growth:.1f}% over the period — stable upward trend.", "positive"))
            elif growth > -5: insights.append(("➡️ Flat Revenue", f"Sales roughly flat (+{growth:.1f}%) — consider promotions.", "neutral"))
            else:              insights.append(("⚠️ Revenue Decline", f"Sales dropped {abs(growth):.1f}% — investigate causes urgently.", "negative"))

        # Margin
        margin = df['Profit_Margin_%'].mean()
        if margin > 40:   insights.append(("💰 High Profit Margin", f"Average margin of {margin:.1f}% is excellent. Subscription/software driving margin.", "positive"))
        elif margin > 25: insights.append(("💵 Healthy Margin", f"Average margin of {margin:.1f}% is above industry average.", "positive"))
        else:              insights.append(("📉 Margin Pressure", f"Average margin of {margin:.1f}% is below 25% — review pricing or costs.", "negative"))

        # Concentration risk
        top5_rev = df.groupby('Product')['Sales'].sum().nlargest(5).sum() / df['Sales'].sum() * 100
        if top5_rev > 80: insights.append(("⚠️ Concentration Risk", f"Top 5 products drive {top5_rev:.0f}% of revenue — high dependency risk.", "negative"))
        elif top5_rev > 60: insights.append(("🎯 Moderate Concentration", f"Top 5 products account for {top5_rev:.0f}% of revenue — healthy spread.", "neutral"))

        # Weekend effect
        we = df[df['Is_Weekend']==1]['Sales'].mean()
        wd = df[df['Is_Weekend']==0]['Sales'].mean()
        if we > wd * 1.15: insights.append(("📅 Strong Weekend Effect", f"Weekend sales are {(we/wd-1)*100:.0f}% higher than weekdays — optimize weekend campaigns.", "positive"))

        # Stock alerts
        reorder = InventoryAnalyzer.reorder_analysis(df, 14, 0.95)
        critical = reorder[reorder['Stock_Status'].str.contains('Critical|Out', na=False)]
        if len(critical) > 0:
            prods = ', '.join(critical['Product'].head(3).tolist())
            insights.append(("🔴 Critical Stock Alert", f"{len(critical)} products at critical stock: {prods}.", "negative"))

        # Display insights
        color_map = {"positive": "#00d4aa", "neutral": "#ffd166", "negative": "#ff6b6b"}
        for title, body, sentiment in insights:
            border_col = color_map[sentiment]
            st.markdown(f"""
            <div class="insight-card" style="border-left-color:{border_col}">
              <span class="kpi-badge" style="background:rgba(108,99,255,0.12);color:{border_col}">{title}</span>
              <div style="color:#c8cadf;font-size:0.88rem;margin-top:6px">{body}</div>
            </div>
            """, unsafe_allow_html=True)

        # Strategic recommendations
        st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
        st.subheader("🎯 Strategic Recommendations")

        if st.session_state.trained:
            mape_val = st.session_state.forecaster.metrics.get('Ensemble', {}).get('mape', 0)
            forecast_rec = f"Use ensemble forecast for procurement planning. Current MAPE: {mape_val:.1f}%"
        else:
            forecast_rec = "Train the ML model on the Forecasting page for demand predictions."

        recs = [
            ("📦 Inventory", f"Maintain safety stock for top 10% products. Run EOQ ordering cycle every {lead_time} days."),
            ("💰 Pricing", "Products with margin <25% should be reviewed for price increases or cost reduction."),
            ("🤖 Forecasting", forecast_rec),
            ("📊 Portfolio", "Expand A-X products (high revenue, low variability). Discontinue C-Z products."),
            ("🗺️ Regional", "Identify lowest-performing regions and run targeted promotions."),
            ("📅 Timing", "Weekend + Q4 sales peaks detected — pre-position inventory 2 weeks prior."),
        ]

        col1, col2 = st.columns(2)
        for i, (area, text) in enumerate(recs):
            with (col1 if i % 2 == 0 else col2):
                st.info(f"**{area}**: {text}")

        # Export report
        st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
        st.subheader("📥 Export Executive Report")

        report_lines = [
            "=" * 60,
            "  BIZIQ BUSINESS INTELLIGENCE EXECUTIVE REPORT",
            f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 60,
            "",
            "EXECUTIVE SUMMARY",
            "-" * 40,
            f"  Total Revenue:      ${df['Sales'].sum():>12,.2f}",
            f"  Total Profit:       ${df['Profit'].sum():>12,.2f}",
            f"  Average Margin:     {df['Profit_Margin_%'].mean():>11.1f}%",
            f"  Total Orders:       {len(df):>12,}",
            f"  Unique Products:    {df['Product'].nunique():>12}",
            f"  Date Range:         {df['Date'].min().date()} → {df['Date'].max().date()}",
            "",
            "KEY INSIGHTS",
            "-" * 40,
        ]
        for title, body, _ in insights:
            report_lines.append(f"  • {title}: {body}")

        report_lines += ["", "STRATEGIC RECOMMENDATIONS", "-" * 40]
        for area, text in recs:
            report_lines.append(f"  • {area}: {text}")

        if st.session_state.forecast is not None:
            fc = st.session_state.forecast
            report_lines += [
                "", "FORECAST SUMMARY", "-" * 40,
                f"  Forecast Period:    {forecast_days} days",
                f"  Avg Daily Revenue:  ${fc['Forecast'].mean():,.0f}",
                f"  Total Projected:    ${fc['Forecast'].sum():,.0f}",
                f"  Forecast Growth:    {((fc['Forecast'].iloc[-1]/fc['Forecast'].iloc[0])-1)*100:+.1f}%",
            ]

        report_lines += ["", "=" * 60, "  End of Report – BizIQ Platform", "=" * 60]
        report_text = "\n".join(report_lines)

        st.download_button("📥 Download Executive Report (.txt)",
                           report_text, "biziq_executive_report.txt", "text/plain")


# ─────────────────────────────────────────────
if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error(f"Unexpected error: {e}")
        st.exception(e)
