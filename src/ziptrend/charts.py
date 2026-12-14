try:
    import plotly.express as px
except ImportError as exc:
    raise ImportError('ziptrend.charts requires plotly. Install it with: pip install "ziptrend[app]"') from exc
from .geography import selected_boundaries, map_view, zip_boundaries

COLORS = ["#2466a8", "#67b7cb", "#e3e8ef", "#ec8eb6", "#ad164c"]


def map_chart(data, mode="ZIP markers", color_range=None, *, states=(), view_data=None, areas=None):
    boundaries = selected_boundaries(states)
    viewport = data if view_data is None else view_data
    heatmap = mode in ("ZIP area heatmap", "Concentration heatmap")
    extent = boundaries
    if heatmap:
        if areas is None:
            areas = zip_boundaries(viewport.zip)
        if not boundaries["features"]:
            extent = areas
    center, zoom = map_view(viewport, extent)
    options = dict(center=center, zoom=zoom, map_style="carto-positron",
                   color_continuous_scale=COLORS, range_color=color_range, height=530)
    if heatmap:
        active = set(data.zip)
        polygons = [feature for feature in areas["features"] if feature["id"] in active]
        available = {feature["id"] for feature in polygons}
        fig = px.choropleth_map(data[data.zip.isin(available)], locations="zip", color="value",
                                geojson={"type": "FeatureCollection", "features": polygons},
                                hover_name="zip", hover_data={"zip": False, "value": ":,.2f"},
                                custom_data=["zip"], **options)
        fig.update_traces(marker_line_color="#26394b", marker_line_width=1.6, marker_opacity=0.86)
    else:
        fig = px.scatter_map(data, lat="latitude", lon="longitude", color="value", hover_name="zip",
                             hover_data={"state": True, "value": ":,.2f", "latitude": False, "longitude": False},
                             custom_data=["zip"], **options)
        fig.update_traces(marker={"size": 15})
        fig.update_layout(clickmode="event+select")
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), coloraxis_colorbar_title="Value")
    if boundaries["features"]:
        # White halo keeps the dark state outline visible over both data and basemap.
        fig.update_layout(map_layers=[
            dict(sourcetype="geojson", source=boundaries, type="line", color="white", line=dict(width=5)),
            dict(sourcetype="geojson", source=boundaries, type="line", color="#18324d", line=dict(width=2.5)),
        ])
    return fig
