import plotly.express as px


def build_chart(df, chart_type: str, title: str):
    """
    Build a Plotly chart based on chart type.
    Assumes df has at least 1–2 columns depending on chart.
    """

    chart_type = chart_type.lower()

    if chart_type == "bar":
        return px.bar(
            df,
            x=df.columns[0],
            y=df.columns[1],
            title=title
        )

    if chart_type == "line":
        return px.line(
            df,
            x=df.columns[0],
            y=df.columns[1],
            title=title
        )

    if chart_type == "histogram":
        return px.histogram(
            df,
            x=df.columns[0],
            title=title
        )

    if chart_type == "scatter":
        return px.scatter(
            df,
            x=df.columns[0],
            y=df.columns[1],
            title=title
        )

    if chart_type == "box":
        return px.box(
            df,
            y=df.columns[0],
            title=title
        )

    if chart_type == "area":
        return px.area(
            df,
            x=df.columns[0],
            y=df.columns[1],
            title=title
        )

    if chart_type == "pie":
        return px.pie(
            df,
            names=df.columns[0],
            values=df.columns[1],
            title=title
        )

    raise ValueError(f"Unsupported chart type: {chart_type}")
