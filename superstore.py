
# SUPERSTORE KPI DASHBOARD (FIXED + CLEAN LAYOUT)
import pandas as pd
from dash import Dash, html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# LOAD DATA

df = pd.read_csv("superstore.csv")
# DATA CLEANING + FEATURE ENGINEERING

df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Ship Date"] = pd.to_datetime(df["Ship Date"])

df["Year"] = df["Order Date"].dt.year
df["Month_Name"] = df["Order Date"].dt.month_name()

df["Shipping_Days"] = (df["Ship Date"] - df["Order Date"]).dt.days

df["Profit Margin %"] = (df["Profit"] / df["Sales"]) * 100


print(df.shape," rows and columns")



# APP
app = Dash(__name__)

# LAYOUT
app.layout = html.Div([

   
    html.H1(
        "SUPERSTORE KPI DASHBOARD",
        style={
            "textAlign": "center",
            "color": "#2c3e50",
            "marginBottom": "25px"
        }
    ),

    # FILTERS

    html.Div([

        html.Div([
            html.Label("Region"),
            dcc.Dropdown(
                id="region_filter",
                options=[{"label": i, "value": i} for i in df["Region"].unique()],
                value=df["Region"].unique().tolist(),
                multi=True
            )
        ], style={"width": "23%", "minWidth": "200px"}),

        html.Div([
            html.Label("Category"),
            dcc.Dropdown(
                id="category_filter",
                options=[{"label": i, "value": i} for i in df["Category"].unique()],
                value=df["Category"].unique().tolist(),
                multi=True
            )
        ], style={"width": "23%", "minWidth": "200px"}),

        html.Div([
            html.Label("Segment"),
            dcc.Dropdown(
                id="segment_filter",
                options=[{"label": i, "value": i} for i in df["Segment"].unique()],
                value=df["Segment"].unique().tolist(),
                multi=True
            )
        ], style={"width": "23%", "minWidth": "200px"}),

        html.Div([
            html.Label("Year"),
            dcc.Dropdown(
                id="year_filter",
                options=[{"label": i, "value": i} for i in sorted(df["Year"].unique())],
                value=sorted(df["Year"].unique()),
                multi=True
            )
        ], style={"width": "23%", "minWidth": "200px"})

    ],
    style={
        "display": "flex",
        "flexWrap": "wrap",
        "gap": "15px",
        "marginBottom": "30px"
    }),

    # KPI CARDS

    html.Div([

        html.Div([html.H3("Total Sales"), html.H2(id="sales_kpi")], className="card"),
        html.Div([html.H3("Total Profit"), html.H2(id="profit_kpi")], className="card"),
        html.Div([html.H3("Profit Margin"), html.H2(id="margin_kpi")], className="card"),
        html.Div([html.H3("Total Orders"), html.H2(id="orders_kpi")], className="card"),
        html.Div([html.H3("Loss Orders"), html.H2(id="loss_kpi")], className="card"),

    ],
    style={
        "display": "flex",
        "flexWrap": "wrap",
        "gap": "15px",
        "justifyContent": "space-between",
        "marginBottom": "30px"
    }),

    # ROW 1
    html.Div([

        dcc.Graph(id="sales_trend_chart", style={"width": "49%", "minWidth": "350px"}),
        dcc.Graph(id="category_chart", style={"width": "49%", "minWidth": "350px"})

    ],
    style={
        "display": "flex",
        "flexWrap": "wrap",
        "gap": "15px",
        "marginBottom": "25px"
    }),

    # ROW 2
    html.Div([

        dcc.Graph(id="segment_chart", style={"width": "49%", "minWidth": "350px"}),
        dcc.Graph(id="discount_chart", style={"width": "49%", "minWidth": "350px"})

    ],
    style={
        "display": "flex",
        "flexWrap": "wrap",
        "gap": "15px",
        "marginBottom": "25px"
    }),

    # ROW 3

    html.Div([

        dcc.Graph(id="top_products_chart", style={"width": "49%", "minWidth": "350px"}),
        dcc.Graph(id="shipping_chart", style={"width": "49%", "minWidth": "350px"})

    ],
    style={
        "display": "flex",
        "flexWrap": "wrap",
        "gap": "15px"
    })

],
style={
    "padding": "30px",
    "backgroundColor": "#f4f6f9",
    "fontFamily": "Arial"
})

# CALLBACK

@app.callback(

    [
        Output("sales_kpi", "children"),
        Output("profit_kpi", "children"),
        Output("margin_kpi", "children"),
        Output("orders_kpi", "children"),
        Output("loss_kpi", "children"),

        Output("sales_trend_chart", "figure"),
        Output("category_chart", "figure"),
        Output("segment_chart", "figure"),
        Output("discount_chart", "figure"),
        Output("top_products_chart", "figure"),
        Output("shipping_chart", "figure")
    ],

    [
        Input("region_filter", "value"),
        Input("category_filter", "value"),
        Input("segment_filter", "value"),
        Input("year_filter", "value")
    ]
)

def update_dashboard(region, category, segment, year):

    filtered_df = df[
        (df["Region"].isin(region)) &
        (df["Category"].isin(category)) &
        (df["Segment"].isin(segment)) &
        (df["Year"].isin(year))
    ]

    # KPI CALCULATION
    total_sales = f"${filtered_df['Sales'].sum():,.0f}"
    total_profit = f"${filtered_df['Profit'].sum():,.0f}"
    profit_margin = round(filtered_df["Profit Margin %"].mean(), 2)
    total_orders = filtered_df["Order ID"].nunique()
    loss_orders = filtered_df[filtered_df["Profit"] < 0]["Order ID"].nunique()

    # SALES TREND
    sales_trend = filtered_df.groupby("Month_Name")["Sales"].sum().reset_index()

    month_order = [
        "January","February","March","April","May","June",
        "July","August","September","October","November","December"
    ]

    sales_trend["Month_Name"] = pd.Categorical(
        sales_trend["Month_Name"],
        categories=month_order,
        ordered=True
    )

    sales_trend = sales_trend.sort_values("Month_Name")

    fig_sales = px.line(sales_trend, x="Month_Name", y="Sales", markers=True, title="Monthly Sales Trend")
    fig_sales.update_layout(title_x=0.5, margin=dict(t=60))

    # CATEGORY

    category_sales = filtered_df.groupby("Category")["Sales"].sum().reset_index()

    fig_category = px.bar(category_sales, x="Category", y="Sales", title="Sales by Category")
    fig_category.update_layout(title_x=0.5, margin=dict(t=60))

    # SEGMENT
    
    segment_sales = filtered_df.groupby("Segment")["Sales"].sum().reset_index()

    fig_segment = px.pie(segment_sales, names="Segment", values="Sales", title="Sales by Segment")
    fig_segment.update_layout(title_x=0.5)

    # DISCOUNT VS PROFIT
    
    fig_discount = px.scatter(
        filtered_df,
        x="Discount",
        y="Profit",
        size="Sales",
        color="Category",
        hover_data=["Product Name"],
        title="Profit vs Discount"
    )
    fig_discount.update_layout(title_x=0.5, margin=dict(t=60))

    # TOP PRODUCTS

    top_products = filtered_df.groupby("Product Name")["Sales"].sum().reset_index()
    top_products = top_products.sort_values("Sales", ascending=False).head(10)

    fig_products = px.bar(top_products, x="Sales", y="Product Name", orientation="h", title="Top Products")
    fig_products.update_layout(title_x=0.5, margin=dict(t=60))

    # SHIPPING

    shipping = filtered_df.groupby("Ship Mode")["Shipping_Days"].mean().reset_index()

    fig_shipping = px.bar(shipping, x="Ship Mode", y="Shipping_Days", title="Average Shipping Days")
    fig_shipping.update_layout(title_x=0.5, margin=dict(t=60))

    return (
        total_sales,
        total_profit,
        f"{profit_margin}%",
        total_orders,
        loss_orders,

        fig_sales,
        fig_category,
        fig_segment,
        fig_discount,
        fig_products,
        fig_shipping
    )

# CSS

app.index_string = '''
<!DOCTYPE html>
<html>
<head>
{%metas%}
<title>Superstore Dashboard</title>
{%favicon%}
{%css%}

<style>
body { margin:0; padding:0; }

.card{
    background:white;
    width:18%;
    min-width:180px;
    padding:20px;
    border-radius:12px;
    text-align:center;
    box-shadow:0px 2px 8px rgba(0,0,0,0.2);
}
</style>

</head>
<body>

{%app_entry%}

<footer>
{%config%}
{%scripts%}
{%renderer%}
</footer>

</body>
</html>
'''
# RUN

if __name__ == "__main__":
    app.run(debug=True)