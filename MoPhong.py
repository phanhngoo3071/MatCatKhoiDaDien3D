import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import plotly.graph_objects as go

st.title("Mô phỏng thiết diện & mặt phẳng Oxyz")

# ========================
# CHỌN CHẾ ĐỘ
# ========================
mode = st.sidebar.selectbox(
    "Chọn chế độ",
    ["Mặt phẳng trong Oxyz", "Thiết diện khối lập phương"]
)

# ========================
# CHẾ ĐỘ 1: MẶT PHẲNG
# ========================
if mode == "Mặt phẳng trong Oxyz":

    st.header("Mặt phẳng ax + by + cz + d = 0")

    # Chia layout
    col1, col2 = st.columns([1, 2])

    # ========================
    # CỘT TRÁI: SLIDER
    # ========================
    with col1:
        st.subheader("Tham số mặt phẳng")

        a = st.slider("a", -5.0, 5.0, 1.0, key="a_plane")
        b = st.slider("b", -5.0, 5.0, 1.0, key="b_plane")
        c = st.slider("c", -5.0, 5.0, 1.0, key="c_plane")
        d = st.slider("d", -10.0, 10.0, 0.0, key="d_plane")

    # ========================
    # CỘT PHẢI: VẼ HÌNH
    # ========================
    with col2:
        fig = plt.figure()
        ax = fig.add_subplot(111, projection='3d')

        x = np.linspace(-5, 5, 20)
        y = np.linspace(-5, 5, 20)
        X, Y = np.meshgrid(x, y)

        # ✅ Xử lý đầy đủ các trường hợp
        if c != 0:
            Z = (-a * X - b * Y - d) / c
            ax.plot_surface(X, Y, Z, alpha=0.5)

        elif b != 0:
            Z = np.linspace(-5, 5, 20)
            X, Z = np.meshgrid(x, Z)
            Y = (-a * X - c * Z - d) / b
            ax.plot_surface(X, Y, Z, alpha=0.5)

        elif a != 0:
            Y = np.linspace(-5, 5, 20)
            Y, Z = np.meshgrid(y, Y)
            X = (-b * Y - c * Z - d) / a
            ax.plot_surface(X, Y, Z, alpha=0.5)

        else:
            st.warning("Phương trình không hợp lệ")

        # Trục tọa độ
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')

        ax.set_box_aspect([1,1,1])
        ax.view_init(elev=20, azim=30)

        # Hiển thị phương trình khi thay đổi số
        def format_coef(k, var):
            if k == 0:
                return ""
            if k == 1:
                return f"+ {var}"
            if k == -1:
                return f"+ (-1){var}"
            if k > 0:
                return f"+ {k}{var}"
            return f"+ ({k}){var}"


        expr = f"{format_coef(a, 'x')} {format_coef(b, 'y')} {format_coef(c, 'z')} + ({d}) = 0"
        expr = expr.replace("+ -", "- ")

        st.latex(expr)

        st.pyplot(fig)
# ========================
# CHẾ ĐỘ 2: THIẾT DIỆN
# ========================
if mode == "Thiết diện khối lập phương":

    st.header("Thiết diện của khối lập phương với mặt phẳng")

    # Chia layout
    col1, col2 = st.columns([1, 2])

    # ========================
    # CỘT TRÁI: SLIDER
    # ========================
    with col1:
        st.subheader("Tham số mặt phẳng")

        a = st.slider("a", -5.0, 5.0, 1.0, key="a_slider")
        b = st.slider("b", -5.0, 5.0, 1.0, key="b_slider")
        c = st.slider("c", -5.0, 5.0, 1.0, key="c_slider")
        d = st.slider("d", -5.0, 5.0, 0.0, key="d_slider")

    # ========================
    # XỬ LÝ HÌNH HỌC
    # ========================
    cube = np.array([
        [0,0,0],[1,0,0],[1,1,0],[0,1,0],
        [0,0,1],[1,0,1],[1,1,1],[0,1,1]
    ])

    edges = [
        (0,1),(1,2),(2,3),(3,0),
        (4,5),(5,6),(6,7),(7,4),
        (0,4),(1,5),(2,6),(3,7)
    ]

    points = []

    for e in edges:
        p1 = cube[e[0]]
        p2 = cube[e[1]]

        f1 = a*p1[0] + b*p1[1] + c*p1[2] + d
        f2 = a*p2[0] + b*p2[1] + c*p2[2] + d

        # ✅ SỬA QUAN TRỌNG: bắt cả trường hợp nằm đúng trên mặt phẳng
        if f1 == 0:
            points.append(p1)
        if f2 == 0:
            points.append(p2)

        if f1 * f2 < 0:
            t = f1 / (f1 - f2)
            point = p1 + t*(p2 - p1)
            points.append(point)

    # ========================
    # CỘT PHẢI: VẼ HÌNH
    # ========================
    with col2:
        fig = plt.figure()
        ax = fig.add_subplot(111, projection='3d')

        # Vẽ khối
        for e in edges:
            p1 = cube[e[0]]
            p2 = cube[e[1]]

            # nếu cạnh phía sau (z lớn hơn)
            if p1[2] > 0.5 and p2[2] > 0.5:
                ax.plot(*zip(p1, p2), linestyle='dashed', color='gray')
            else:
                ax.plot(*zip(p1, p2), color='black')

        # Vẽ thiết diện
        if len(points) >= 3:
            points_np = np.array(points)

            center = points_np.mean(axis=0)

            def angle(p):
                return np.arctan2(p[1] - center[1], p[0] - center[0])

            points_sorted = sorted(points_np, key=angle)

            poly = Poly3DCollection([points_sorted], alpha=0.6, color='cyan')
            ax.add_collection3d(poly)

        # Vẽ điểm
        for p in points:
            ax.scatter(p[0], p[1], p[2], color='red')

        ax.view_init(elev=20, azim=30)
        ax.set_xlim(0,1)
        ax.set_ylim(0,1)
        ax.set_zlim(0,1)
        ax.set_box_aspect([1,1,1])

        # Hiển thị phương trình khi thay đổi số
        def format_coef(k, var):
            if k == 0:
                return ""
            if k == 1:
                return f"+ {var}"
            if k == -1:
                return f"+ (-1){var}"
            if k > 0:
                return f"+ {k}{var}"
            return f"+ ({k}){var}"


        expr = f"{format_coef(a, 'x')} {format_coef(b, 'y')} {format_coef(c, 'z')} + ({d}) = 0"
        expr = expr.replace("+ -", "- ")

        st.latex(expr)

        st.pyplot(fig)