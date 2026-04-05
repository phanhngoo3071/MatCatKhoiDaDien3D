import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(layout="wide")

# ========================
# HEADER
# ========================
st.markdown("# 🔷 Mô phỏng thiết diện khối đa diện 3D")
st.markdown("### 🎯 Tương tác trực quan - Xoay, zoom, thay đổi mặt phẳng")

# ========================
# SIDEBAR
# ========================
st.sidebar.header("⚙️ Điều khiển")

shape = st.sidebar.selectbox("Chọn khối", [
    "Lập phương", "Tứ diện", "Lăng trụ tam giác"
])

st.sidebar.markdown("### ✏️ Mặt phẳng ax + by + cz + d = 0")
a = st.sidebar.number_input("a", value=0.0)
b = st.sidebar.number_input("b", value=0.0)
c = st.sidebar.number_input("c", value=1.0)
d = st.sidebar.number_input("d", value=-0.5)

# ========================
# HIỂN THỊ PHƯƠNG TRÌNH
# ========================

def format_equation(a, b, c, d):
    terms = []

    if a != 0:
        terms.append(f"{a}x")
    if b != 0:
        terms.append(f"{'+' if b>0 and terms else ''}{b}y")
    if c != 0:
        terms.append(f"{'+' if c>0 and terms else ''}{c}z")
    if d != 0:
        terms.append(f"{'+' if d>0 and terms else ''}{d}")

    if not terms:
        return "0 = 0"

    return " ".join(terms) + " = 0"

eq = format_equation(a, b, c, d)

st.markdown("## 📐 Phương trình mặt phẳng")
st.latex(eq.replace("+ -", "- "))
st.success(f"Phương trình: {eq}")

# ========================
# TẠO KHỐI
# ========================
if shape == "Lập phương":
    V = np.array([
        [0,0,0],[1,0,0],[1,1,0],[0,1,0],
        [0,0,1],[1,0,1],[1,1,1],[0,1,1]
    ])
    edges = [
        (0,1),(1,2),(2,3),(3,0),
        (4,5),(5,6),(6,7),(7,4),
        (0,4),(1,5),(2,6),(3,7)
    ]
elif shape == "Tứ diện":
    V = np.array([
        [0,0,0],[1,0,0],[0.5,1,0],[0.5,0.5,1]
    ])
    edges = [(0,1),(1,2),(2,0),(0,3),(1,3),(2,3)]
else:
    V = np.array([
        [0,0,0],[1,0,0],[0.5,1,0],
        [0,0,1],[1,0,1],[0.5,1,1]
    ])
    edges = [
        (0,1),(1,2),(2,0),
        (3,4),(4,5),(5,3),
        (0,3),(1,4),(2,5)
    ]

# ========================
# GIAO TUYẾN
# ========================
def intersect(p1, p2):
    f1 = a*p1[0] + b*p1[1] + c*p1[2] + d
    f2 = a*p2[0] + b*p2[1] + c*p2[2] + d

    if f1 * f2 > 0:
        return None
    if abs(f1 - f2) < 1e-9:
        return None

    t = f1 / (f1 - f2)
    return p1 + t*(p2 - p1)

points = []
for e in edges:
    p = intersect(V[e[0]], V[e[1]])
    if p is not None:
        points.append(p)

# chuẩn hóa
if len(points) > 0:
    points = np.vstack(points)
else:
    points = np.empty((0, 3))

# loại trùng
def unique_points(pts):
    unique = []
    for p in pts:
        if not any(np.linalg.norm(p-q) < 1e-6 for q in unique):
            unique.append(p)
    return np.array(unique)

points = unique_points(points)

# sắp xếp
def sort_pts(pts):
    center = pts.mean(axis=0)
    angles = np.arctan2(pts[:,1]-center[1], pts[:,0]-center[0])
    return pts[np.argsort(angles)]

if len(points) >= 3:
    points = sort_pts(points)

# diện tích
def polygon_area(pts):
    if len(pts) < 3:
        return 0
    area = 0
    origin = pts[0]
    for i in range(1, len(pts)-1):
        v1 = pts[i] - origin
        v2 = pts[i+1] - origin
        area += np.linalg.norm(np.cross(v1, v2)) / 2
    return area

area = polygon_area(points)

# ========================
# LAYOUT 2 CỘT
# ========================
col1, col2 = st.columns([2,1])

# ========================
# VẼ 3D (ĐẸP)
# ========================
with col1:
    fig = go.Figure()

    # 🔷 KHUNG KHỐI (1 trace duy nhất)
    x_lines, y_lines, z_lines = [], [], []

    for e in edges:
        p1, p2 = V[e[0]], V[e[1]]
        x_lines += [p1[0], p2[0], None]
        y_lines += [p1[1], p2[1], None]
        z_lines += [p1[2], p2[2], None]

    fig.add_trace(go.Scatter3d(
        x=x_lines,
        y=y_lines,
        z=z_lines,
        mode='lines',
        line=dict(width=5),
        name="Khung"
    ))

    # 🔴 THIẾT DIỆN
    if len(points) >= 3:
        fig.add_trace(go.Mesh3d(
            x=points[:,0],
            y=points[:,1],
            z=points[:,2],
            opacity=0.7,
            color='red',
            name="Thiết diện"
        ))

        fig.add_trace(go.Scatter3d(
            x=points[:,0],
            y=points[:,1],
            z=points[:,2],
            mode='markers',
            marker=dict(size=5),
            name="Đỉnh"
        ))

    fig.update_layout(
        showlegend=False,
        scene=dict(
            xaxis_title='X',
            yaxis_title='Y',
            zaxis_title='Z'
        ),
        margin=dict(l=0, r=0, b=0, t=0)
    )

    st.plotly_chart(fig, use_container_width=True)

# ========================
# THÔNG TIN
# ========================
with col2:
    st.markdown("## 📊 Kết quả")

    if len(points) == 0:
        st.warning("⚠️ Không có thiết diện")
    else:
        df = pd.DataFrame(points, columns=["x","y","z"])
        st.dataframe(df)

        st.success(f"📐 Diện tích: {area:.4f}")

        csv = df.to_csv(index=False).encode()
        st.download_button("📥 Tải CSV", csv, "section.csv")

# ========================
# FOOTER
# ========================
st.markdown("---")
st.markdown("💡 UI PRO - Gọn | Đẹp | Không trace rác | Dùng nộp bài")