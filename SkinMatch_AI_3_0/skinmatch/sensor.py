from pathlib import Path
import numpy as np
import plotly.graph_objects as go


def figure(scores):
    rows = Path(__file__).with_name("face.obj").read_text().splitlines()
    v = np.array([list(map(float, l.split()[1:])) for l in rows if l.startswith("v ")])
    f = np.array(
        [
            [int(q.split("/")[0]) - 1 for q in l.split()[1:]]
            for l in rows
            if l.startswith("f ")
        ]
    )
    x, y, z = v.T
    weights = np.array(
        [
            np.exp(-((x - a) ** 2 + (y - b) ** 2) / r)
            for a, b, r in [
                (0, 6, 15),
                (-4, -1, 10),
                (4, -1, 10),
                (0, 0, 5),
                (0, -7, 9),
            ]
        ]
    )
    red = np.average(
        np.broadcast_to(np.array(scores)[:, None], weights.shape),
        axis=0,
        weights=weights,
    )
    colors = np.clip((red / 70)[:, None], 0, 1)
    rgb = (1 - colors) * [248, 224, 200] + colors * [183, 41, 55]
    lips = [
        61,
        185,
        40,
        39,
        37,
        0,
        267,
        269,
        270,
        409,
        291,
        375,
        321,
        405,
        314,
        17,
        84,
        181,
        91,
        146,
        78,
        191,
        80,
        81,
        82,
        13,
        312,
        311,
        310,
        415,
        308,
        324,
        318,
        402,
        317,
        14,
        87,
        178,
        88,
        95,
    ]
    rgb[lips] = [181, 99, 103]
    fig = go.Figure()

    def mesh(p, t, **kwargs):
        fig.add_trace(
            go.Mesh3d(
                x=p[:, 0],
                y=p[:, 2] * -1,
                z=p[:, 1],
                i=t[:, 0],
                j=t[:, 1],
                k=t[:, 2],
                lighting=dict(
                    ambient=0.57, diffuse=0.75, specular=0.13, roughness=0.78
                ),
                lightposition=dict(x=-15, y=-40, z=45),
                hoverinfo="skip",
                showscale=False,
                **kwargs
            )
        )

    mesh(v, f, vertexcolor=["rgb(%d,%d,%d)" % tuple(c) for c in rgb])

    def line(idx, col, width):
        p = v[idx]
        fig.add_trace(
            go.Scatter3d(
                x=p[:, 0],
                y=-p[:, 2] - 0.045,
                z=p[:, 1],
                mode="lines",
                line=dict(color=col, width=width),
                hoverinfo="skip",
            )
        )

    for idx in [[70, 63, 105, 66, 107], [336, 296, 334, 293, 300]]:
        line(idx, "#684138", 6)
    for idx, col in [
        (
            [
                33,
                246,
                161,
                160,
                159,
                158,
                157,
                173,
                133,
                155,
                154,
                153,
                145,
                144,
                163,
                7,
            ],
            "#fcf3e7",
        ),
        (
            [
                263,
                466,
                388,
                387,
                386,
                385,
                384,
                398,
                362,
                382,
                381,
                380,
                374,
                373,
                390,
                249,
            ],
            "#fcf3e7",
        ),
        (
            [
                78,
                191,
                80,
                81,
                82,
                13,
                312,
                311,
                310,
                415,
                308,
                324,
                318,
                402,
                317,
                14,
                87,
                178,
                88,
                95,
            ],
            "#603436",
        ),
    ]:
        p = v[idx]
        c = p.mean(axis=0)
        c[2] += 0.28
        n = len(p)
        mesh(
            np.vstack([p, c]),
            np.array([[n, i, (i + 1) % n] for i in range(n)]),
            color=col,
        )
        line(idx[: n // 2 + 1], "#503438", 3)
        if n == 16:
            for r, color in [(0.32, "#453128"), (0.16, "#171921")]:
                theta = np.linspace(0, np.pi * 2, 40, endpoint=False)
                c[2] += 0.025
                ring = (
                    c
                    + np.array(
                        [r * np.cos(theta), r * np.sin(theta), np.zeros_like(theta)]
                    ).T
                )
                mesh(
                    np.vstack([ring, c]),
                    np.array([[40, i, (i + 1) % 40] for i in range(40)]),
                    color=color,
                )
    hidden = dict(visible=False)
    fig.update_layout(
        height=430,
        margin=dict(l=0, r=0, t=0, b=0),
        showlegend=False,
        paper_bgcolor="#f6efe9",
        scene=dict(
            xaxis=hidden,
            yaxis=hidden,
            zaxis=hidden,
            aspectmode="data",
            dragmode="orbit",
            camera=dict(
                eye=dict(x=0.16, y=-1.52, z=0.03), projection=dict(type="orthographic")
            ),
        ),
    )
    return fig
