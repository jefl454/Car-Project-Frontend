import streamlit as st
import requests
import pandas as pd

import os
API_URL = os.getenv("API_URL","http://127.0.0.1:8000")


st.set_page_config(
    page_title="Hệ thống dự đoán giá xe",
    layout="wide"
)

# LẤY MENU TỪ QUERY PARAM
params = st.query_params
page = params.get("page", "dashboard")

# HEADER
st.markdown(
    """
    <h1 style="margin-bottom:30px;"> 🚗 Hệ thống dự đoán giá xe </h1>
    """,
    unsafe_allow_html=True
)

# ĐỊNH DẠNG CSS 
st.markdown("""
<style>

/* Header + Menu */
.stMarkdownContainer{
    padding:0;
    margin:0;
}

.stMarkdownContainer h1{
    padding:0;
    margin:0;
}

.menu-box{
    padding-top:10px;
}

.menu-title{
    font-size:20px;
    font-weight:700;
    margin-bottom:28px;
}

.menu-link{
    display:block;
    text-decoration:none !important;
    color:#1f2937 !important;
    font-size:18px;
    font-weight:600;
    padding:14px 18px;
    margin-bottom:18px;
    border-radius:12px;
    background-color:#f3f4f6;
    border:1px solid #e5e7eb;
}

.menu-link:hover{
    background-color:#e5e7eb;
}

.menu-link.active{
    background-color:#1f2937;
    color:white !important;
}

/* Ẩn header Streamlit */
header[data-testid="stHeader"]{
    display:none;
}

div[data-testid="stAppViewContainer"] > .main{
    padding-top:0;
}

/* Layout */
.block-container{
    padding-top:1rem;
}

</style>
""", unsafe_allow_html=True)

# LAYOUT 2 CỘT
left_col, right_col = st.columns([1.1, 4.5])

with left_col:
    st.markdown("### Chức năng")
    if st.button("📊 Dashboard", use_container_width=True):
        st.query_params["page"] = "dashboard"
        st.rerun()

    if st.button("🔍 Dự đoán một xe", use_container_width=True):
        st.query_params["page"] = "predict"
        st.rerun()

    if st.button("📌 Đánh giá giá xe", use_container_width=True):
        st.query_params["page"] = "decision"
        st.rerun()

    if st.button("📂 Batch CSV", use_container_width=True):
        st.query_params["page"] = "batch"
        st.rerun()

    if st.button("🚗 Chi tiết xe", use_container_width=True):
        st.query_params["page"] = "car_detail"
        st.rerun()

    if st.button("📋 Danh sách xe", use_container_width=True):
        st.query_params["page"] = "cars"
        st.rerun()

with right_col:

    # DASHBOARD
    if page == "dashboard":
        st.subheader("📊 Dashboard tổng quan")
        col1, col2 = st.columns(2)
        res = requests.get(f"{API_URL}/cars/by-fuel")
        if res.status_code == 200:
            df = pd.DataFrame(res.json())
            col1.markdown("#### Xe theo nhiên liệu")
            col1.bar_chart(df.set_index("fuel_name")["total_cars"])

        res = requests.get(f"{API_URL}/cars/by-state")
        if res.status_code == 200:
            df = pd.DataFrame(res.json())
            col2.markdown("#### Xe theo bang")
            col2.bar_chart(df.set_index("state_code")["total_cars"])

        res = requests.get(f"{API_URL}/cars/by-manufacturer")
        if res.status_code == 200:
            df = pd.DataFrame(res.json()).head(15)
            st.markdown("#### Top hãng xe theo số lượng")
            st.bar_chart(df.set_index("manufacturer_name")["total_cars"])

    # DỰ ĐOÁN MỘT XE
    elif page == "predict":
        st.subheader("Dự đoán giá xe")
        c1, c2 = st.columns(2)
        with c1:
            year = st.number_input("Năm sản xuất", 1980, 2026, 2018)
            fuel = st.selectbox("Nhiên liệu", ["gas", "diesel", "electric", "hybrid", "other"])
            title_status = st.selectbox(
                "Tình trạng xe",
                ["clean", "rebuilt", "salvage"]
            )
            state_code = st.text_input( "Bang", "CA")
        with c2:
            odometer = st.number_input("Số km đã đi", 0, 1000000, 80000)
            transmission = st.selectbox("Hộp số", ["automatic", "manual", "other"])
            manufacturer = st.text_input("Hãng xe","Toyota")

        if st.button("Dự đoán giá", use_container_width=True):
            payload = {
                "year": year,
                "odometer": odometer,
                "manufacturer_name": manufacturer,
                "fuel_name": fuel,
                "transmission_name": transmission,
                "title_status_name": title_status,
                "state_code": state_code
            }
            res = requests.post(f"{API_URL}/predict/", json=payload)

            if res.status_code == 200:
                price = res.json()["predicted_price"]
                st.success(f"💰 Giá dự đoán: {price:,.0f} USD")
            else:
                st.error("Không gọi được API dự đoán.")

    # ĐÁNH GIÁ GIÁ XE
    elif page == "decision":
        st.subheader("Đánh giá mức giá đang rao bán")
        c1, c2 = st.columns(2)
        with c1:
            year = st.number_input("Năm sản xuất", 1980, 2025, 2018)
            fuel = st.selectbox("Nhiên liệu", ["gas", "diesel", "electric", "hybrid", "other"])
            title_status = st.selectbox(
                "Tình trạng xe",
                ["clean", "rebuilt", "salvage"]
            )
            state_code = st.text_input( "Bang", "CA")
        with c2:
            odometer = st.number_input("Số km đã đi", 0, 1000000, 80000)
            transmission = st.selectbox("Hộp số", ["automatic", "manual", "other"])
            manufacturer = st.text_input("Hãng xe","Toyota")
            actual_price = st.number_input("Giá đang rao bán", 0, 1000000, 30000)

        if st.button("Đánh giá", use_container_width=True):
            payload = {
                "year": year,
                "odometer": odometer,
                "manufacturer_name": manufacturer,
                "fuel_name": fuel,
                "transmission_name": transmission,
                "title_status_name": title_status,
                "state_code": state_code,
                "actual_price": actual_price
            }
            res = requests.post(f"{API_URL}/predict/decision", json=payload)

            if res.status_code == 200:
                data = res.json()
                a, b, c = st.columns(3)
                a.metric("Giá dự đoán", f"{data['predicted_price']:,.0f} USD")
                b.metric("Chênh lệch", f"{data['difference_percent']}%")
                c.metric("Đánh giá", data["decision"])
            else:
                st.error("Không gọi được API đánh giá.")

    # BATCH CSV
    elif page == "batch":
        st.subheader("📂 Dự đoán theo lô từ file CSV")
        st.markdown(
            """
            File CSV cần có các cột:
            `year,odometer,manufacturer_name,fuel_name,transmission_name,title_status_name,state_code,actual_price`
            """
        )

        file = st.file_uploader("Chọn file CSV", type=["csv"])

        if file is not None:
            st.write("File đã chọn:", file.name)

            if st.button("Xử lý file", use_container_width=True):
                res = requests.post(
                    f"{API_URL}/batch/upload",
                    files={"file": (file.name, file, "text/csv")}
                )
                if res.status_code == 200:
                    st.success("Xử lý thành công!")
                    st.download_button(
                        label="⬇️ Tải file kết quả",
                        data=res.content,
                        file_name="batch_prediction_result.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                else:
                    st.error("Không xử lý được file.")

    # Chi TIẾT XE
    elif page == "car_detail":

        st.subheader("🚗 Chi tiết xe")

        car_id = st.number_input(
            "ID xe",
            min_value=1,
            step=1
        )

        if st.button("Xem chi tiết", use_container_width=True):
            res = requests.get(
                f"{API_URL}/cars/{car_id}"
            )
            if res.status_code == 200:
                data = res.json()
                if len(data) == 0:
                    st.warning("Không tìm thấy xe")
                else:
                    car = data[0]
                    st.json(car)
            else:
                st.error(res.text)

    # DANH SÁCH XE CÓ LỌC
    elif page == "cars":
        st.subheader("📋 Danh sách xe")
        c1, c2 = st.columns(2)

        with c1:
            manufacturer = st.text_input("Hãng xe","Toyota")
            min_price = st.number_input( "Giá tối thiểu", min_value=0, value=0)

        with c2:
            state_code = st.text_input("Bang","CA")
            max_price = st.number_input("Giá tối đa", min_value=0, value=100000)

        if st.button("Tìm kiếm", use_container_width=True):
            params = {}
            if manufacturer:
                params["manufacturer"] = manufacturer
            if state_code:
                params["state_code"] = state_code
            if min_price > 0:
                params["min_price"] = min_price
            if max_price > 0:
                params["max_price"] = max_price

            res = requests.get(
                f"{API_URL}/cars/list",
                params=params
            )

            if res.status_code == 200:
                df = pd.DataFrame(res.json())
                st.write(f"Tìm thấy {len(df)} xe")
                st.dataframe(
                    df,
                    use_container_width=True
                )
            else:
                st.error(res.text)

