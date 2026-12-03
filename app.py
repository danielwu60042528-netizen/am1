import streamlit as st
import pandas as pd

st.set_page_config(page_title="長照 2.0 A單位個案管理系統", layout="wide")
st.title("🏥 社區整合型服務中心 (A單位) 個案管理系統")
st.caption("支援直接匯入 ltc_case_management_100_mock.csv 進行即時管理與分析")

default_data = [
    {"個案編號": "CASE-001", "所屬A單位": "桃園市A單位-01", "行政區": "中壢區", "年齡": 78, "性別": "女", "CMS失能等級": "第 4 級", "身分別": "一般戶", "照顧及專業服務核定額度": 18580, "預估每月使用額度": 15200, "預估每月自付額": 2432, "主要照顧問題": "沐浴困難、主要照顧者負荷重", "擬定媒合服務項目": "居家服務(BA01, BA07)、喘息服務(GA09)", "派案狀態": "已照會執行", "評估日期": "2026-10-12", "下次追蹤日期": "2027-01-12"},
    {"個案編號": "CASE-002", "所屬A單位": "桃園市A單位-02", "行政區": "桃園區", "年齡": 84, "性別": "男", "CMS失能等級": "第 7 級", "身分別": "長照中低收", "照顧及專業服務核定額度": 32090, "預估每月使用額度": 29800, "預估每月自付額": 1490, "主要照顧問題": "中風後肢體無力、需定期復健", "擬定媒合服務項目": "專業服務(CA07居家復能)、交通接送(DA01)", "派案狀態": "已照會執行", "評估日期": "2026-11-01", "下次追蹤日期": "2027-02-01"},
    {"個案編號": "CASE-003", "所屬A單位": "桃園市A單位-01", "行政區": "平鎮區", "年齡": 69, "性別": "女", "CMS失能等級": "第 3 級", "身分別": "一般戶", "照顧及專業服務核定額度": 15460, "預估每月使用額度": 12000, "預估每月自付額": 1920, "主要照顧問題": "輕度失智、日間獨居安全疑慮", "擬定媒合服務項目": "日間照顧中心(BB03)", "派案狀態": "擬定計畫中", "評估日期": "2026-11-20", "下次追蹤日期": "2027-02-20"},
]

if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame(default_data)

with st.sidebar:
    st.header("📂 資料匯入與篩選")
    uploaded_file = st.file_uploader("匯入 CSV 檔案", type=["csv"])
    if uploaded_file is not None:
        st.session_state.df = pd.read_csv(uploaded_file)
        st.success(f"成功載入 {len(st.session_state.df)} 筆資料！")
    df = st.session_state.df
    keyword = st.text_input("關鍵字搜尋 (編號 / 問題 / 服務)")
    sel_dist = st.selectbox("行政區", ["全部"] + sorted(df["行政區"].dropna().unique().tolist()))
    sel_cms = st.selectbox("CMS 失能等級", ["全部"] + sorted(df["CMS失能等級"].dropna().unique().tolist()))
    sel_status = st.selectbox("派案狀態", ["全部"] + sorted(df["派案狀態"].dropna().unique().tolist()))
filtered_df = df.copy()
if keyword:
    mask = (
        filtered_df["個案編號"].astype(str).str.contains(keyword, case=False, na=False) |
        filtered_df["主要照顧問題"].astype(str).str.contains(keyword, case=False, na=False) |
        filtered_df["擬定媒合服務項目"].astype(str).str.contains(keyword, case=False, na=False)
    )
    filtered_df = filtered_df[mask]
if sel_dist != "全部":
    filtered_df = filtered_df[filtered_df["行政區"] == sel_dist]
if sel_cms != "全部":
    filtered_df = filtered_df[filtered_df["CMS失能等級"] == sel_cms]
if sel_status != "全部":
    filtered_df = filtered_df[filtered_df["派案狀態"] == sel_status]

col1, col2, col3, col4 = st.columns(4)
col1.metric("管理個案總數", f"{len(filtered_df)} 人", f"涵蓋 {filtered_df['行政區'].nunique()} 個行政區")
col2.metric("重度失能 (CMS 7-8級)", f"{filtered_df['CMS失能等級'].isin(['第 7 級', '第 8 級']).sum()} 人")
col3.metric("待派案 / 擬定計畫中", f"{(filtered_df['派案狀態'] != '已照會執行').sum()} 件")
total_quota = int(filtered_df["照顧及專業服務核定額度"].sum())
total_used = int(filtered_df["預估每月使用額度"].sum())
col4.metric("核定月補助總額度", f"${total_quota:,}", f"平均使用率 {round(total_used / total_quota * 100) if total_quota > 0 else 0}%")

st.divider()
tab1, tab2, tab3 = st.tabs(["📋 個案管理列表", "➕ 新增個案", "📊 數據統計圖表"])

with tab1:
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)
    st.download_button("⬇️ 下載目前篩選結果 (CSV)", data=filtered_df.to_csv(index=False).encode("utf-8-sig"), file_name="ltc_filtered.csv", mime="text/csv")

with tab2:
    with st.form("add_case_form"):
        c1, c2, c3 = st.columns(3)
        new_dist = c1.text_input("行政區", "桃園區")
        new_gender = c2.selectbox("性別", ["女", "男"])
        new_age = c3.number_input("年齡", min_value=1, max_value=120, value=75)
        c4, c5 = st.columns(2)
        new_cms = c4.selectbox("CMS失能等級", ["第 2 級", "第 3 級", "第 4 級", "第 5 級", "第 6 級", "第 7 級", "第 8 級"], index=2)
        new_id_type = c5.selectbox("身分別", ["一般戶", "長照中低收", "長照低收"])
        new_problem = st.text_input("主要照顧問題", "沐浴困難、主要照顧者負荷重")
        new_service = st.text_input("擬定媒合服務項目", "居家服務(BA01, BA07)")
        if st.form_submit_button("儲存個案"):
            quota_map = {"第 2 級": 10020, "第 3 級": 15460, "第 4 級": 18580, "第 5 級": 24100, "第 6 級": 28070, "第 7 級": 32090, "第 8 級": 36180}
            quota = quota_map[new_cms]
            used = round(quota * 0.85)
            rate_val = 0.16 if new_id_type == "一般戶" else (0.05 if new_id_type == "長照中低收" else 0)
            new_row = pd.DataFrame([{
                "個案編號": f"CASE-{len(st.session_state.df)+1:03d}", "所屬A單位": "桃園市A單位-01",
                "行政區": new_dist, "年齡": new_age, "性別": new_gender, "CMS失能等級": new_cms,
                "身分別": new_id_type, "照顧及專業服務核定額度": quota, "預估每月使用額度": used,
                "預估每月自付額": round(used * rate_val), "主要照顧問題": new_problem,
                "擬定媒合服務項目": new_service, "派案狀態": "擬定計畫中",
                "評估日期": str(pd.Timestamp.today().date()), "下次追蹤日期": "2027-03-03"
            }])
            st.session_state.df = pd.concat([new_row, st.session_state.df], ignore_index=True)
            st.success("已新增個案！請切換回「個案管理列表」查看。")

with tab3:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("各行政區個案數分佈")
        st.bar_chart(filtered_df["行政區"].value_counts())
    with col_b:
        st.subheader("CMS 失能等級分佈")
        st.bar_chart(filtered_df["CMS失能等級"].value_counts())
