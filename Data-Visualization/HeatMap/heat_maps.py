"""Build the productivity heat map used by this example."""
import plotly.express as px
import numpy as np


def build_heatmap(rows=5, columns=3, rng=None):
    """Return the generated matrix and Plotly figure for ``rows x columns``.

    For an ``r x c`` matrix, matrix generation and figure construction process
    ``r*c`` cells, so the data-dependent work is O(r*c). This describes the
    construction path, not browser rendering or fixed process startup.
    """
    if rows < 1 or columns < 1:
        raise ValueError("rows and columns must be positive")

    if rng is None:
        rng = np.random
    data = rng.randint(low=0, high=50, size=(columns, rows))

    fig = px.imshow(
        data,
        labels=dict(x="X Axis Title", y="Y Axis Title", color="Productivity"),
        x=[f"Product {i}" for i in range(rows)],
        y=[f"Type {i}" for i in range(columns)],
    )
    fig.layout.template = "plotly_dark"
    fig.update_xaxes(side="top")
    fig.update_layout(
        title="Heat Map ",
        xaxis_tickangle=-45,
        autosize=False,
        width=600,
        height=600,
        margin=dict(l=50, r=50, b=100, t=100, pad=4),
    )
    return data, fig


def main():
    np.random.seed(42)
    _data, fig = build_heatmap(rows=5, columns=3)
    fig.show()


if __name__ == "__main__":
    main()
