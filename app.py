import streamlit as st
import folium
from streamlit_folium import st_folium
import networkx as nx
from haversine import haversine
import os
from PIL import Image
import matplotlib.pyplot as plt

# ===========================
# PAGE CONFIG
# ===========================
st.set_page_config(page_title="Java Graph Visualizer", layout="wide")

# ===========================
# SIDEBAR MENU
# ===========================
st.sidebar.title("Menu")
menu = st.sidebar.radio("Choose Menu", ["Profile", "Graph", "City Connection Map"])


# ===========================
# PAGE 1 – TEAM PROFILE 
# ===========================
if menu == "Profile":
    st.title("Team Profile")
    col1, col2, col3 = st.columns(3)

    def load_square_image(filename, width=250):
        here = os.path.dirname(__file__)
        path = os.path.join(here, filename)

        if os.path.exists(path):
            st.image(path, width=width)  # tidak gepeng!
        else:
            st.write("Image not found")

    # --- Member 1 ---
    with col1:
        load_square_image("kartika.jpg", width=250)
        st.write("**Name:** Kartika Putri Salsabila")
        st.write("**Program:** Actuarial Science")
        st.write("**Role:** Programmer")

    # --- Member 2 ---
    with col2:
        load_square_image("keisha.jpg", width=250)
        st.write("**Name:** Keisha Alisha Nara Rikin")
        st.write("**Program:** Actuarial Science")
        st.write("**Role:** Programmer")

    # --- Member 3 ---
    with col3:
        load_square_image("velove.jpg", width=250)
        st.write("**Name:** Velove Jennifer Suoth")
        st.write("**Program:** Actuarial Science")
        st.write("**Role:** Programmer")

    st.stop()
# ===========================
# PAGE 2 – GRAPH (Degree + Adjacency Matrix)
# ===========================
if menu == "Graph":
    import pandas as pd
    st.title("Graph Visualization – Degree & Adjacency Matrix")

    # input sederhana tanpa teks panjang
    col_a, col_b = st.columns([1,1])
    with col_a:
        n_nodes = st.number_input("", min_value=1, max_value=200, value=5, step=1, key="n_nodes")
    with col_b:
        n_edges = st.number_input("", min_value=0, max_value=1000, value=4, step=1, key="n_edges")

    # validasi maksimum edges untuk simple undirected graph
    max_edges = int(n_nodes * (n_nodes - 1) / 2)
    if n_edges > max_edges:
        n_edges = max_edges
        st.session_state["n_edges"] = n_edges  # sinkronkan UI value jika melebihi

    # build / rebuild graph otomatis saat salah satu input berubah
    import random
    G = nx.Graph()
    G.add_nodes_from(range(n_nodes))
    possible_edges = [(i, j) for i in range(n_nodes) for j in range(i+1, n_nodes)]
    random.shuffle(possible_edges)
    chosen_edges = possible_edges[:n_edges]
    G.add_edges_from(chosen_edges)

    # Visualisasi graph
    st.subheader("📌 Graph Visualization")
    pos = nx.spring_layout(G, seed=42)
    fig, ax = plt.subplots(figsize=(6,6))
    nx.draw_networkx_nodes(G, pos, node_color='skyblue', node_size=700, ax=ax)
    nx.draw_networkx_edges(G, pos, ax=ax)
    nx.draw_networkx_labels(G, pos, font_color='white', ax=ax)
    ax.set_axis_off()
    st.pyplot(fig)

    # Degree
    st.subheader("📌 Degree of Each Node")
    degrees = dict(G.degree())
    deg_df = pd.DataFrame.from_dict(degrees, orient='index', columns=["degree"]).sort_index()
    deg_df.index.name = "node"
    st.dataframe(deg_df, use_container_width=True)

    # Adjacency Matrix
    st.subheader("📌 Adjacency Matrix")
    adj_matrix = nx.to_numpy_array(G, dtype=int)
    adj_df = pd.DataFrame(adj_matrix, index=range(n_nodes), columns=range(n_nodes))
    st.dataframe(adj_df, use_container_width=True)

    # Download adjacency matrix as CSV
    csv = adj_df.to_csv(index=True)
    st.download_button("Download adjacency matrix (CSV)", data=csv, file_name="adjacency_matrix.csv", mime="text/csv")

    st.stop()
# ===========================
# PAGE 3 – CITY MAP + SHORTEST PATH
# ===========================
if menu == "City Connection Map":
    st.title("City Network Visualization — Java (West / Central / East)")

    provinces = {
        "West Java": {
            "Bandung": (-6.9175, 107.6191),
            "Bekasi": (-6.2383, 106.9756),
            "Bogor": (-6.5971, 106.8060),
            "Depok": (-6.4025, 106.7942),
            "Sukabumi": (-6.9293, 106.9260),
            "Cirebon": (-6.7373, 108.5500),
            "Garut": (-7.2279, 107.9087),
            "Tasikmalaya": (-7.3274, 108.2207),
            "Karawang": (-6.3227, 107.3375),
            "Purwakarta": (-6.5569, 107.4381),
        },
        "Central Java": {
            "Semarang": (-6.9667, 110.4167),
            "Surakarta": (-7.5656, 110.8316),
            "Magelang": (-7.4728, 110.2172),
            "Pekalongan": (-6.8909, 109.6615),
            "Tegal": (-6.8690, 109.1386),
            "Purwokerto": (-7.4314, 109.2460),
            "Kudus": (-6.8083, 110.8317),
            "Salatiga": (-7.3333, 110.5),
            "Sukoharjo": (-7.5644, 110.8256),
        },
        "East Java": {
            "Surabaya": (-7.2575, 112.7521),
            "Malang": (-7.9836, 112.6214),
            "Kediri": (-7.8650, 112.0019),
            "Blitar": (-8.0875, 112.1508),
            "Banyuwangi": (-8.2170, 114.3748),
            "Madiun": (-7.6336, 111.5167),
            "Probolinggo": (-7.7546, 113.2179),
            "Bojonegoro": (-7.1519, 111.8694),
        }
    }

    edges_by_province = {
        "West Java": [
            ("Bandung", "Garut"), ("Bandung", "Purwakarta"), ("Purwakarta", "Karawang"),
            ("Bekasi", "Karawang"), ("Bogor", "Depok"), ("Bogor", "Sukabumi"),
            ("Cirebon", "Tasikmalaya"), ("Tasikmalaya", "Garut"), ("Sukabumi", "Bandung"),
            ("Bekasi", "Bogor"), ("Bandung", "Tasikmalaya")
        ],
        "Central Java": [
            ("Semarang", "Salatiga"), ("Salatiga", "Magelang"), ("Semarang", "Kudus"),
            ("Pekalongan", "Tegal"), ("Pekalongan", "Purwokerto"),
            ("Surakarta", "Magelang"), ("Purwokerto", "Surakarta")
        ],
        "East Java": [
            ("Surabaya", "Madiun"), ("Surabaya", "Probolinggo"), ("Malang", "Banyuwangi"),
            ("Kediri", "Blitar"), ("Madiun", "Kediri"), ("Surabaya", "Kediri"),
            ("Probolinggo", "Banyuwangi")
        ]
    }

    province = st.selectbox("Choose Province", ["West Java", "Central Java", "East Java"])
    city_options = list(provinces[province].keys())
    selected_cities = st.multiselect("Select Cities", city_options, default=city_options)

    # BUILD GRAPH
    G = nx.Graph()
    for city, coord in provinces[province].items():
        G.add_node(city, pos=coord)
    for a, b in edges_by_province[province]:
        if a in provinces[province] and b in provinces[province]:
            d = haversine(provinces[province][a], provinces[province][b])
            G.add_edge(a, b, weight=d)

    # SHORTEST PATH SIDEBAR
    st.sidebar.header("Shortest Path (Dijkstra)")
    start_city = st.sidebar.selectbox("Start city", city_options)
    end_city = st.sidebar.selectbox("End city", city_options)
    compute = st.sidebar.button("Compute shortest path")

    # MAP CENTER
    coords = [provinces[province][c] for c in selected_cities]
    center_lat = sum([c[0] for c in coords]) / len(coords)
    center_lon = sum([c[1] for c in coords]) / len(coords)

    m = folium.Map(location=[center_lat, center_lon], zoom_start=8)

    # Draw cities
    for city in selected_cities:
        lat, lon = provinces[province][city]
        folium.Marker([lat, lon], popup=city).add_to(m)

    # Draw edges
    for (a, b) in edges_by_province[province]:
        if a in selected_cities and b in selected_cities:
            folium.PolyLine([provinces[province][a],
                             provinces[province][b]],
                             color="red", weight=2.5, opacity=0.6).add_to(m)

    # Shortest path calculation
    if compute:
        try:
            path = nx.dijkstra_path(G, start_city, end_city, weight="weight")
            length = nx.dijkstra_path_length(G, start_city, end_city, weight="weight")
            st.sidebar.success(f"Shortest path: {' → '.join(path)}")
            st.sidebar.info(f"Total distance: {length:.2f} km")

            route_coords = [provinces[province][node] for node in path]
            folium.PolyLine(route_coords, color="darkred", weight=6, opacity=0.8).add_to(m)

        except:
            st.sidebar.error("No route available.")

    st.subheader("Interactive Map")
    st_folium(m, width=900, height=550)