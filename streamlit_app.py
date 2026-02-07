import streamlit as st
import pandas as pd
import ast
import plotly.express as px
import numpy as np

st.set_page_config(page_title="Coffee Explorer", page_icon="☕", layout="wide")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('df_selected.csv')
    
    # Data Cleaning Helper
    def safe_literal_eval(val):
        try:
            return ast.literal_eval(val)
        except (ValueError, SyntaxError):
            return []

    # Clean list-like columns
    # We keep the original columns for filtering, but create new ones for analysis
    df['origin_list'] = df['origin_country'].apply(safe_literal_eval)
    df['process_list'] = df['processing_method'].apply(safe_literal_eval)
    df['flavour_list'] = df['flavour_profile'].apply(safe_literal_eval)
    df['varietal_list'] = df['varietal'].apply(safe_literal_eval)

    # Helper to get the first item for primary categorization
    def get_primary(lst):
        return lst[0] if isinstance(lst, list) and len(lst) > 0 else 'Unknown'

    df['primary_origin'] = df['origin_list'].apply(get_primary)
    df['primary_process'] = df['process_list'].apply(get_primary)
    
    # Ensure numeric columns are numeric
    df['price_per_kg'] = pd.to_numeric(df['price_per_kg'], errors='coerce')
    df['cupping_score'] = pd.to_numeric(df['cupping_score'], errors='coerce')
    df['altitude'] = pd.to_numeric(df['altitude'], errors='coerce')
    
    return df

df = load_data()

# Sidebar Navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Home", "Filtered Search", "User Guide"])

if page == "Home":
    st.title("Welcome to Coffee Data Explorer ☕")
    st.markdown("Dashboard overview of the coffee dataset.")

    # Top Metrics
    col1, col2, col3 = st.columns(3)
    
    total_coffees = len(df)
    avg_price = df['price_per_kg'].mean()
    median_price = df['price_per_kg'].median()

    col1.metric("Total Coffees", f"{total_coffees}")
    col2.metric("Avg Price/Kg", f"€{avg_price:.2f}")
    col3.metric("Median Price/Kg", f"€{median_price:.2f}")

    st.markdown("---")

    # Row 1: Origins and Roast
    col3, col4 = st.columns(2)

    with col3:
        st.subheader("Top Coffee Origins")
        country_counts = df['primary_origin'].value_counts().reset_index()
        country_counts.columns = ['country', 'count']
        
        fig_orig = px.bar(
            country_counts.head(10), 
            x='country', 
            y='count',
            color='count',
            color_continuous_scale='Sunset',
            title="<b>Coffee Count by Origin</b>",
            height=400
        )
        fig_orig.update_layout(xaxis_title="", yaxis_title="Count", coloraxis_showscale=False)
        st.plotly_chart(fig_orig, use_container_width=True)

    with col4:
        st.subheader("Roast Level Distribution")
        roast_counts = df['roast'].value_counts().reset_index()
        roast_counts.columns = ['Roast Level', 'Count']
        
        # Custom colors for Roast
        roast_colors = {
            'Light': '#d4a373',   # Light Brown
            'Medium': '#a66e4e',  # Medium Brown
            'Dark': '#4a2c2a'     # Dark Brown
        }
        
        fig_roast = px.pie(roast_counts, values='Count', names='Roast Level', 
                           color='Roast Level', color_discrete_map=roast_colors,
                           hole=0.4, title="Proportion of Roast Levels")
        fig_roast.update_traces(textposition='inside', textinfo='label+percent')
        st.plotly_chart(fig_roast, use_container_width=True)

    st.markdown("---")

    # Row 2: Price Distribution
    st.subheader("Price per Kg Trends")
    # price_cap = df['price_per_kg'].quantile(0.95)
    # filtered_prices = df[df['price_per_kg'] < price_cap]
    
    # Calculate histogram manually using numpy to ensure line plot style works across versions
    prices = df['price_per_kg'].dropna()
    counts, bin_edges = np.histogram(prices, bins=50)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    
    # Create a temporary dataframe for plotting
    hist_df = pd.DataFrame({'Price per Kg (€)': bin_centers, 'Count': counts})
    
    # Use px.area to mimic the polygon/line distribution
    fig_price = px.area(hist_df, x='Price per Kg (€)', y='Count',
                        title=f"Price Distribution Curve (All Data)",
                        markers=False)
    
    fig_price.update_traces(line=dict(color='#2c3e50')) # Dark blue-grey line
    fig_price.update_layout(yaxis_title="Frequency / Count")
    st.plotly_chart(fig_price, use_container_width=True)

    # Row 3: Processing Methods
    st.subheader("Top Processing Methods")
    process_counts = df['primary_process'].value_counts().head(10).reset_index()
    process_counts.columns = ['Process Method', 'Count']
    fig_process = px.bar(process_counts, x='Count', y='Process Method', orientation='h',
                         labels={'Count': 'Number of Coffees', 'Process Method': 'Processing Method'}, 
                         title="Most Common Processing Methods",
                         color='Count', color_continuous_scale='Viridis') # Using a scale for variety
    st.plotly_chart(fig_process, use_container_width=True)

elif page == "Filtered Search":
    st.title("Filtered Search 🔍")
    st.write("Filter to find your specific coffee needs.")
    
    # Custom CSS for Sticky Tabs
    # Sidebar Filters
    st.sidebar.header("Basic Filters")
    
    # --- Prepare Filter Options ---
    
    
    # 1. Origin Type (Basic)
    all_otypes = sorted(df['origin_type'].dropna().unique().tolist())
    sel_otype = st.sidebar.selectbox("Origin Type", ["Any"] + all_otypes)
    
    # 2. Roast Level (Basic)
    all_roasts = sorted(df['roast'].dropna().unique().tolist())
    sel_roast = st.sidebar.selectbox("Roast Level", ["Any"] + all_roasts)
    
    # 3. Origin Country (Basic)
    all_countries = sorted(list(set([item for sublist in df['origin_list'] for item in sublist if item])))
    sel_country = st.sidebar.multiselect("Origin Country", all_countries, placeholder="Any")

    # --- Separator: Deep Filter ---
    st.sidebar.markdown("---")
    st.sidebar.subheader("Deep Filter")

    # 4. Processing Method (Deep - Sorted by Frequency)
    all_procs_flat = [item for sublist in df['process_list'] for item in sublist]
    proc_counts = pd.Series(all_procs_flat).value_counts()
    sorted_procs = proc_counts.index.tolist()
    sel_process = st.sidebar.multiselect("Processing Method", sorted_procs, placeholder="Any")

    # 5. Flavour Profile (Deep - Sorted by Frequency)
    all_flavors_flat = [item for sublist in df['flavour_list'] for item in sublist]
    flavor_counts = pd.Series(all_flavors_flat).value_counts()
    sorted_flavors = flavor_counts.index.tolist()
    sel_flavor = st.sidebar.multiselect("Flavour Profile", sorted_flavors, placeholder="Any")
    
    # 6. Varietal (Deep - Sorted by Frequency)
    all_vars_flat = [item for sublist in df['varietal_list'] for item in sublist]
    var_counts = pd.Series(all_vars_flat).value_counts()
    sorted_vars = var_counts.index.tolist()
    sel_varietal = st.sidebar.multiselect("Varietal", sorted_vars, placeholder="Any")

    # --- Separator: Numeric Ranges ---
    st.sidebar.markdown("---")
    st.sidebar.subheader("Numeric Ranges")

    # 7. Altitude (Range)
    min_alt = float(df['altitude'].min())
    max_alt = float(df['altitude'].max())
    if pd.isna(min_alt): min_alt, max_alt = 0.0, 3000.0
    sel_alt = st.sidebar.slider("Altitude (m)", min_alt, max_alt, (min_alt, max_alt))

    # 8. Cupping Score (Range)
    min_score = float(df['cupping_score'].min())
    max_score = float(df['cupping_score'].max())
    if pd.isna(min_score): min_score, max_score = 0.0, 100.0
    sel_score = st.sidebar.slider("Cupping Score", min_score, max_score, (min_score, max_score))

    # 9. Price per Kg (Range)
    min_price = float(df['price_per_kg'].min())
    max_price = float(df['price_per_kg'].max())
    if pd.isna(min_price): min_price, max_price = 0.0, 500.0
    sel_price_range = st.sidebar.slider("Price per Kg (€)", min_price, max_price, (min_price, max_price))

    # --- Apply Filters ---
    filtered_df = df.copy()

    # Roast
    if sel_roast != "Any":
        filtered_df = filtered_df[filtered_df['roast'] == sel_roast]
        
    # Origin Type
    if sel_otype != "Any":
        filtered_df = filtered_df[filtered_df['origin_type'] == sel_otype]
        
    # Flavour
    if sel_flavor:
        # Check intersection: if any selected flavor exists in the coffee's flavor list
        filtered_df = filtered_df[filtered_df['flavour_list'].apply(lambda x: not set(x).isdisjoint(sel_flavor))]
        
    # Cupping Score
    # Only sort/filter if the range is narrowed. If full range, keep NaNs (don't filter).
    if (sel_score[0] > min_score) or (sel_score[1] < max_score):
        filtered_df = filtered_df[
            (filtered_df['cupping_score'] >= sel_score[0]) & 
            (filtered_df['cupping_score'] <= sel_score[1])
        ]
    
    # Origin Country
    if sel_country:
         filtered_df = filtered_df[filtered_df['origin_list'].apply(lambda x: not set(x).isdisjoint(sel_country))]
         
    # Processing Method
    if sel_process:
        filtered_df = filtered_df[filtered_df['process_list'].apply(lambda x: not set(x).isdisjoint(sel_process))]

    # Altitude
    # Only filter if range is narrowed
    if (sel_alt[0] > min_alt) or (sel_alt[1] < max_alt):
        filtered_df = filtered_df[
            (filtered_df['altitude'] >= sel_alt[0]) & 
            (filtered_df['altitude'] <= sel_alt[1])
        ]
    
    # Varietal
    if sel_varietal:
        filtered_df = filtered_df[filtered_df['varietal_list'].apply(lambda x: not set(x).isdisjoint(sel_varietal))]

    # Price per Kg
    # Only filter if range is narrowed. If full range, keep NaNs.
    if (sel_price_range[0] > min_price) or (sel_price_range[1] < max_price):
        filtered_df = filtered_df[
            (filtered_df['price_per_kg'] >= sel_price_range[0]) & 
            (filtered_df['price_per_kg'] <= sel_price_range[1])
        ]

    
    # Check if results are empty
    if filtered_df.empty:
        st.info("ℹ️ No coffee found with these filters. Please adjust your search criteria.")
        st.stop()

    # Sort results by Price (High to Low)
    filtered_df = filtered_df.sort_values(by='price_per_kg', ascending=False).reset_index(drop=True)

    # --- Display Results Helper Function ---
    def render_dashboard_tab(data, suffix, outliers_removed=False, outlier_df=None, thresholds=None, active_filters=None):
        """
        Renders the table and insights for a given dataframe.
        suffix: unique string for session state keys (e.g. 'clean', 'all')
        Uses shared pagination state 'shared_page_index' to keep pages in sync.
        """
        st.subheader(f"Results: {len(data)} coffees found")
        
        # Pagination Logic (Shared)
        items_per_page = 10
        page_key = 'shared_page_index'
        
        if page_key not in st.session_state:
            st.session_state[page_key] = 0
            
        total_items = len(data)
        total_pages = max(1, int(np.ceil(total_items / items_per_page)))
        
        # Clamp page to valid range (crucial when switching tabs with different item counts)
        if st.session_state[page_key] >= total_pages:
            st.session_state[page_key] = total_pages - 1
        if st.session_state[page_key] < 0:
            st.session_state[page_key] = 0
            
        start_idx = st.session_state[page_key] * items_per_page
        end_idx = start_idx + items_per_page
        
        display_cols = ['coffee_name', 'price_per_kg', 'roast', 'origin_type', 'origin_country', 'varietal_list', 'processing_method', 'cupping_score', 'flavour_profile', 'altitude']
        safe_cols = [c for c in display_cols if c in data.columns]
        
        # Display Table
        st.dataframe(data[safe_cols].iloc[start_idx:end_idx], use_container_width=True)
        
        # Pagination Controls
        if total_pages > 1:
            # Layout: [Buffer, Prev, Label1, Input, Label2, Next, Buffer]
            c1, c2, c3, c4, c5, c6, c7 = st.columns([5, 1.2, 0.8, 1.2, 0.8, 1.2, 5])
            
            def change_page(delta):
                st.session_state[page_key] += delta
                
            def set_page():
                try:
                    target = st.session_state[f'goto_{suffix}']
                    if 1 <= target <= total_pages:
                        st.session_state[page_key] = target - 1
                except:
                    pass

            # Previous Button
            with c2:
                if st.session_state[page_key] > 0:
                    st.button("◀ Prev", on_click=change_page, args=(-1,), key=f'prev_{suffix}')
                    
            # "Page" Label
            with c3:
                st.markdown("<div style='text-align: right; padding-top: 8px;'>Page</div>", unsafe_allow_html=True)
                
            # Input Field
            with c4:
                st.number_input(
                    "Page", 
                    min_value=1, 
                    max_value=total_pages, 
                    value=st.session_state[page_key] + 1, 
                    step=1, 
                    key=f'goto_{suffix}', 
                    on_change=set_page,
                    label_visibility="collapsed"
                )
            
            # "/ Total" Label
            with c5:
                st.markdown(f"<div style='text-align: left; padding-top: 8px;'>of {total_pages}</div>", unsafe_allow_html=True)
                
            # Next Button
            with c6:
                if st.session_state[page_key] < total_pages - 1:
                    st.button("Next ▶", on_click=change_page, args=(1,), key=f'next_{suffix}')

        # --- Analysis & Insights ---
        # 1. Main Insights Expander
        with st.expander(f"📊 Price Distribution ({'Outliers Removed' if outliers_removed else 'Full Market Data'})", expanded=True):
            if thresholds and outliers_removed:
                 st.info(f"ℹ️ **Statistical Outlier Thresholds (IQR Method):**  \n"
                    f"Upper Fence: **€{thresholds[0]:.2f}** (Anything above this is considered an outlier) | "
                    f"Lower Fence: **€{thresholds[1]:.2f}**")
            
            if len(data) > 0:
                # Row 1: Key Price & Score Visualization
                st.subheader("Price & Cupping Score Overview")
                row1_col1, row1_col2 = st.columns([2, 1])
                
                with row1_col1:
                    # Price Distribution Chart
                    price_data = data['price_per_kg'].dropna()
                    if not price_data.empty:
                        counts, bins = np.histogram(price_data, bins=30)
                        bin_centers = 0.5 * (bins[:-1] + bins[1:])
                        
                        title_text = f"<b>Price Distribution</b> (Excluding outliers)" if outliers_removed else "<b>Price Distribution</b> (All Data)"
                        
                        fig_dist = px.area(
                            x=bin_centers, y=counts,
                            labels={'x': 'Price per Kg (€)', 'y': 'Frequency'},
                            title=title_text,
                            template="plotly_white",
                            height=300
                        )
                        fig_dist.update_traces(line_color='#2cc069', fillcolor='rgba(46, 204, 113, 0.2)')
                        fig_dist.update_layout(hovermode="x unified", margin=dict(l=20, r=20, t=40, b=20))
                        st.plotly_chart(fig_dist, use_container_width=True, key=f'chart_dist_{suffix}')
                    else:
                        st.info("Not enough data for distribution.")

                with row1_col2:
                    st.markdown("""
                    <div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; border: 1px solid #e9ecef;">
                        <h4 style="margin-top: 0;">Summary Stats</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    avg_p = data['price_per_kg'].mean()
                    med_p = data['price_per_kg'].median()
                    min_p = data['price_per_kg'].min()
                    max_p = data['price_per_kg'].max()
                    
                    c1, c2 = st.columns(2)
                    help_text = "Calculated on current view"
                    c1.metric("Avg Price", f"€{avg_p:.2f}", help=help_text)
                    c2.metric("Median Price", f"€{med_p:.2f}", help=help_text)
                    
                    st.markdown(f"**Range:** €{min_p:.1f} — €{max_p:.1f}")
                    st.divider()
                    
                    
                avg_s = data['cupping_score'].mean()
                med_s = data['cupping_score'].median()
                min_s = data['cupping_score'].min()
                max_s = data['cupping_score'].max()

                if pd.notna(avg_s):
                    st.metric("Avg Cupping Score", f"{avg_s:.2f}", delta_color="off")
                    # Compact statistical summary
                    st.caption(f"**Range:** {min_s:.1f} - {max_s:.1f} | **Median:** {med_s:.2f}")
                else:
                    st.metric("Avg Cupping Score", "N/A")

        # 2. Segmented Trends Expander
        with st.expander("📊 Price Segment Analysis (Top 3 Trends)", expanded=True):
            st.info("""
            **ℹ️ How are these price categories determined? (Statistical Quartiles)**
            - **🟢 Budget (Bottom 25%)**: Prices below Q1. Most affordable.
            - **🔵 Standard (Middle 50%)**: Prices between Q1 and Q3. Typical market range.
            - **🟣 Premium (Top 25%)**: Prices above Q3. High-end/exclusive.
            """)
            
            # Calculate Quartiles
            price_series = data['price_per_kg'].dropna()
            if not price_series.empty:
                q1 = price_series.quantile(0.25)
                q3 = price_series.quantile(0.75)
            else:
                q1, q3 = 0, 0
                
            # Split Data
            df_low = data[data['price_per_kg'] <= q1]
            df_mid = data[(data['price_per_kg'] > q1) & (data['price_per_kg'] <= q3)]
            df_high = data[data['price_per_kg'] > q3]
            
            # Helper: Get Top N as DataFrame
            def get_top_n_df(df_in, col, n=3):
                if df_in.empty: return pd.DataFrame()
                flat_list = [item for sublist in df_in[col] for item in sublist if item]
                if not flat_list: return pd.DataFrame()
                counts = pd.Series(flat_list).value_counts().head(n).reset_index()
                counts.columns = ['item', 'count']
                return counts

            # Helper: Create Mini Bar Chart (Fixed Alignment)
            def create_mini_bar(df_chart, color_scale, title):
                if df_chart.empty:
                    return None
                fig = px.bar(
                    df_chart, 
                    x='count', 
                    y='item', 
                    orientation='h',
                    text='count',
                    color='count',
                    color_continuous_scale=color_scale
                )
                fig.update_layout(
                    title=dict(text=title, font=dict(size=14), x=0),
                    height=180,
                    margin=dict(l=150, r=0, t=30, b=0), # Fixed left margin for alignment
                    xaxis=dict(visible=False),
                    yaxis=dict(title=None, categoryorder='total ascending', visible=True),
                    coloraxis_showscale=False,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)'
                )
                fig.update_traces(textposition='inside', insidetextanchor='middle')
                return fig

            def generate_conclusions(df_low, df_mid, df_high, active_filters, suffix):
                """Generates refined rule-based insights with statistical guards and numerical context."""
                insights = []
                # Statistical guard: Minimum items in a segment to make a valid claim
                MIN_N = 3 
                
                # Helper to get dominant item and its count
                def get_stats(df, col):
                    if df.empty or len(df) < MIN_N: return None, 0
                    items = [i for sublist in df[col] for i in sublist]
                    if not items: return None, 0
                    counts = pd.Series(items).value_counts()
                    top_item = counts.idxmax()
                    n = int(counts.max())
                    return top_item, n

                # --- 1. Flavor Distribution Shift ---
                if not (active_filters and active_filters.get('flavors')):
                    fav_low, n_low = get_stats(df_low, 'flavour_list')
                    fav_high, n_high = get_stats(df_high, 'flavour_list')
                    if fav_low and fav_high:
                        if fav_low == fav_high:
                            insights.append(f"🎯 **Flavor Prevalence:** In this sample, `{fav_low}` tends to be the leading profile across both Budget (n={n_low}) and Premium (n={n_high}) segments.")
                        else:
                            insights.append(f"🔄 **Flavor Distribution Shift:** Data suggests a transition in flavor prevalence: `{fav_low}` is most frequent in Budget (n={n_low}), while `{fav_high}` tends to appear more in the Premium tier (n={n_high}).")

                # --- 2. Origin Concentration ---
                if not (active_filters and active_filters.get('countries')):
                    all_res = pd.concat([df_low, df_mid, df_high])
                    if len(all_res) >= MIN_N:
                        origin_counts = pd.Series([i for sublist in all_res['origin_list'] for i in sublist]).value_counts()
                        if not origin_counts.empty:
                            top_origin = origin_counts.idxmax()
                            count = int(origin_counts.max())
                            share = (count / len(all_res)) * 100
                            # Only mention if it's potentially notable
                            if share > 40:
                                insights.append(f"🌍 **Origin Concentration:** `{top_origin}` appears frequently in this selection (n={count}, approx. {share:.0f}% of sample), suggesting limited origin diversity in results.")

                # --- 3. Processing Methodology ---
                if not (active_filters and active_filters.get('processes')):
                    proc_low, n_p_low = get_stats(df_low, 'process_list')
                    proc_high, n_p_high = get_stats(df_high, 'process_list')
                    if proc_low and proc_high and proc_low == proc_high:
                        insights.append(f"⚙️ **Processing Consistency:** The `{proc_low}` methodology appears most frequent across all price points (Budget n={n_p_low}, Premium n={n_p_high}).")

                # --- 4. Quality vs Price Trend ---
                avg_score_low = df_low['cupping_score'].mean() if len(df_low) >= MIN_N else None
                avg_score_high = df_high['cupping_score'].mean() if len(df_high) >= MIN_N else None
                if pd.notna(avg_score_low) and pd.notna(avg_score_high):
                    score_diff = avg_score_high - avg_score_low
                    if score_diff > 2:
                        insights.append(f"💎 **Quality-Price Correlation:** Premium options in this sample tend to have higher average cupping scores (avg {avg_score_high:.1f}) compared to Budget (avg {avg_score_low:.1f}), suggesting a potential cupping score jump (+{score_diff:.1f} pts).")

                # --- 5. Price Dispersion (Raw Tab Only) ---
                if suffix == 'raw':
                    all_res = pd.concat([df_low, df_mid, df_high])
                    max_p = all_res['price_per_kg'].max()
                    avg_p = all_res['price_per_kg'].mean()
                    if max_p > avg_p * 2.5:
                        insights.append(f"🚀 **Price Dispersion:** The presence of high-priced outliers (max €{max_p:.0f} vs avg €{avg_p:.0f}) suggests a niche of high-valuation speciality lots in this data.")

                return insights

            # Render Columns
            # Use 'gap="medium"' for better spacing between columns
            seg_col1, seg_col2, seg_col3 = st.columns(3, gap="medium")
            
            def render_segment_column(column, title, df_seg, color_emoji):
                with column:
                    # Wrap content in a bordered container for a "card" look
                    with st.container(border=True): 
                        st.markdown(f"### {color_emoji} {title}")
                        if df_seg.empty:
                            st.info("No data")
                            return
                            
                        avg_p = df_seg['price_per_kg'].mean()
                        st.caption(f"Count: {len(df_seg)} | Avg: €{avg_p:.2f}")
                        st.markdown("---")
                        
                        # Top 3 Flavors (Pink/Red)
                        df_flav = get_top_n_df(df_seg, 'flavour_list', 3)
                        if not df_flav.empty:
                            st.plotly_chart(create_mini_bar(df_flav, 'Burg', '🏷️ Top Flavors'), use_container_width=True, key=f'flav_{title}_{suffix}')
                        
                        # Top 3 Origins (Teal/Green)
                        df_orig = get_top_n_df(df_seg, 'origin_list', 3)
                        if not df_orig.empty:
                            st.plotly_chart(create_mini_bar(df_orig, 'Tealgrn', '🌍 Top Origins'), use_container_width=True, key=f'orig_{title}_{suffix}')
                        
                        # Top 3 Processes (Orange/Brown)
                        df_proc = get_top_n_df(df_seg, 'process_list', 3)
                        if not df_proc.empty:
                            st.plotly_chart(create_mini_bar(df_proc, 'YlOrBr', '⚙️ Top Processes'), use_container_width=True, key=f'proc_{title}_{suffix}')
                        
                        # Top 3 Varietals (Purple/Blue)
                        df_var = get_top_n_df(df_seg, 'varietal_list', 3)
                        if not df_var.empty:
                            st.plotly_chart(create_mini_bar(df_var, 'Purples', '🌿 Top Varietals'), use_container_width=True, key=f'var_{title}_{suffix}')

            # Budget / Low (Q1)
            render_segment_column(seg_col1, f"Budget (< €{q1:.1f})", df_low, "🟢")
            
            # Standard / Mid (Q2-Q3)
            render_segment_column(seg_col2, f"Standard (€{q1:.1f} - €{q3:.1f})", df_mid, "🔵")
            
            # Premium / High (Q4)
            render_segment_column(seg_col3, f"Premium (> €{q3:.1f})", df_high, "🟣")

        # --- 💡 Automated Conclusions ---
        st.markdown("---")
        conclusions = generate_conclusions(df_low, df_mid, df_high, active_filters, suffix)
        if conclusions:
            with st.expander("💡 Market Conclusions & Insights", expanded=True):
                for insight in conclusions:
                    st.markdown(f"- {insight}")
                
                st.divider()
                st.caption("""
                **Statistical Methodology Note:**
                - **Price Segments:** Defined by Sample Quartiles ($Q_1$ 25th, $Q_3$ 75th percentiles).
                - **Trends:** Calculated using Categorical Mode Analysis (Frequency count $n$).
                - **Quality Trends:** Based on Mean Cupping Score comparison ($\Delta\mu$) between segments.
                - **Outliers:** Identified using the Interquartile Range (IQR) method ($Q_3 + 1.5 \\times IQR$).
                """)
        else:
            st.info("ℹ️ No statistically significant insights found for this specific filter combination.")

        # 3. High Price Outliers Expander (Only for Outliers Removed View)
        if outliers_removed and outlier_df is not None and not outlier_df.empty:
            with st.expander(f"💎 High Price Outliers (> €{thresholds[0]:.0f}) — {len(outlier_df)} items", expanded=True):
                st.caption("These items are excluded from the distribution chart and summary stats in this tab.")
                
                display_outliers = outlier_df[['coffee_name', 'price_per_kg']].copy()
                display_outliers['price_per_kg'] = display_outliers['price_per_kg'].apply(lambda x: f"€{x:.2f}")
                display_outliers.columns = ['Coffee Name', 'Price per Kg']
                
                st.dataframe(display_outliers, use_container_width=True, height=200, hide_index=True)


    # --- Calculate Outliers Once ---
    price_series = filtered_df['price_per_kg'].dropna()
    if not price_series.empty:
        Q1 = price_series.quantile(0.25)
        Q3 = price_series.quantile(0.75)
        IQR = Q3 - Q1
        upper_fence = Q3 + (1.5 * IQR)
        lower_fence = Q1 - (1.5 * IQR)
    else:
        upper_fence = float('inf')
        lower_fence = float('-inf')

    non_outliers = filtered_df[filtered_df['price_per_kg'] <= upper_fence]
    outlier_data = filtered_df[filtered_df['price_per_kg'] > upper_fence].sort_values(by='price_per_kg', ascending=False)

    # --- Custom CSS for Tabs ---
    st.markdown("""
    <style>
    /* Center the tabs */
    div[data-baseweb="tab-list"] {
        justify-content: center;
    }
    /* Increase font size and weight: Adjusted to balanced size */
    button[data-baseweb="tab"] {
        font-size: 2.2rem !important; 
        font-weight: 700 !important;
    }
    button[data-baseweb="tab"] > div {
        font-size: 2.2rem !important; 
        font-weight: 700 !important;
    }
    button[data-baseweb="tab"] p {
        font-size: 2.2rem !important; 
        font-weight: 700 !important;
    }
    
    /* Also increase Expander Headers to be proportional */
    div[data-testid="stExpander"] summary p {
        font-size: 1.25rem;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # --- Render Tabs ---
    tab_clean, tab_raw = st.tabs(["📉 Without Outliers (Standard)", "📈 With Outliers (All Data)"])

    # --- Active Filters Dictionary for Conclusions ---
    active_filters = {
        'countries': sel_country,
        'flavors': sel_flavor,
        'processes': sel_process,
        'varietals': sel_varietal
    }

    with tab_clean:
        render_dashboard_tab(
            data=non_outliers, 
            suffix='clean', 
            outliers_removed=True, 
            outlier_df=outlier_data, 
            thresholds=(upper_fence, lower_fence),
            active_filters=active_filters
        )

    with tab_raw:
        render_dashboard_tab(
            data=filtered_df, 
            suffix='raw', 
            outliers_removed=False,
            active_filters=active_filters
        )

elif page == "User Guide":
    st.title("📖 User Guide (Manual Book)")
    st.markdown("""
    Welcome to **Coffee Explorer**! This dashboard is designed to help you discover the best coffees based on accurate market data. 
    Below is a detailed guide on how to effectively use the features in this application.
    """)

    with st.expander("🔍 1. Filtered Search: How to Find Your Coffee", expanded=True):
        st.markdown("""
        This feature is the core of the dashboard. You can filter thousands of coffee entries using the three categories in the sidebar:
        
        - **Basic Filters**: Use these for quick filtering based on Country (*Origin Country*), Type (*Origin Type*), and Roast Level (*Roast Level*).
        - **Deep Filter**: 
            - **Processing Method, Flavour Profile, & Varietal**: These filters are sorted by **Popularity** (data appearing most frequently in the market will be at the top).
            - You can select multiple items (multiselect) to narrow your search.
        - **Numeric Ranges**: 
            - Slide these to define ranges for **Price**, **Cupping Score**, or **Altitude**.
            - *Tip: To find the highest quality coffees, focus on the Cupping Score filter at 85+.*
        """)

    with st.expander("📈 2. Understanding Tabs: Without Outliers vs. All Data", expanded=True):
        st.markdown("""
        In the search results, you will see two main tabs:
        
        1.  **📉 Without Outliers (Standard)**: 
            - This tab uses the **IQR (Interquartile Range)** statistical formula to exclude coffees with "rare/extreme" prices.
            - Perfect for viewing **normal market conditions** and comparing fair pricing.
            2.  **📈 With Outliers (All Data)**: 
            - This tab displays all data without exception.
            - Perfect for looking for **collector items, competition winners, or limited editions** where prices are significantly above average.
        """)

    with st.expander("💡 3. How to Read Market Conclusions & Insights"):
        st.markdown("""
        At the bottom of each tab, the system automatically summarizes the data for you:
        
        - **Flavor Distribution Shift**: Indicates whether there is a difference in flavor prevalence between cheaper (*Budget*) and more expensive (*Premium*) coffees.
        - **Origin Concentration**: Tells you which country currently dominates the market stock in your selection.
        - **Quality-Price Correlation**: Tells you if, statistically, a higher price correlates with a higher **Cupping Score** (and the specific increase).
        - **Statistical n=**: The letter 'n' indicates the number of coffees analyzed in that sample.
        """)

    with st.expander("🌟 4. Practical Examples (Case Study)"):
        st.info("""
        **Case A: Finding 'Best Value' Coffee (High Quality, Affordable Price)**
        1. Go to **Filtered Search**.
        2. In the **Numeric Ranges** section, set *Cupping Score* to **86 - 90**.
        3. Set *Price per Kg* to **€0 - €40**.
        4. View the results in the **Without Outliers** tab. You will find high-scoring coffees at competitive prices.
        """)
        
        st.success("""
        **Case B: Finding Taste Trends in Premium Coffee**
        1. In the sidebar, select **Origin Country: Indonesia**.
        2. Look at the **Price Segment Analysis** section in the main tab.
        3. Compare the **Premium** vs. **Budget** columns. You can see if expensive Indonesian coffees tend to have different flavor profiles (e.g., more *Floral/Acidic*) compared to *Budget* ones (e.g., *Chocolate/Nutty*).
        """)

    st.divider()
    st.caption("If you encounter any errors or need further assistance, please contact the data administration team.")
