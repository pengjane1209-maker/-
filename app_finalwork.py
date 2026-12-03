import streamlit as st
import pandas as pd
import random
from datetime import datetime
import streamlit.components.v1 as components

# 1. 網頁基本設定
st.set_page_config(
    page_title="大學生省錢吃飯推薦系統",
    page_icon="🍱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 精準同步雙模式配色（淺色：暖心便當風 ／ 深色：溫潤暖石板灰，非死黑）
st.markdown("""
    <style>
        /* === 1. 淺色模式（暖心便當風） === */
        html[data-custom-theme="light"] .stApp {
            background-color: #FFFDF7 !important;
            color: #2C2520 !important;
        }
        html[data-custom-theme="light"] header[data-testid="stHeader"] {
            background-color: transparent !important;
        }
        html[data-custom-theme="light"] [data-testid="stSidebar"] {
            background-color: #F7F1E5 !important;
        }
        html[data-custom-theme="light"] h1,
        html[data-custom-theme="light"] h2,
        html[data-custom-theme="light"] h3,
        html[data-custom-theme="light"] h4,
        html[data-custom-theme="light"] p,
        html[data-custom-theme="light"] label,
        html[data-custom-theme="light"] [data-testid="stMetricValue"],
        html[data-custom-theme="light"] [data-testid="stMetricLabel"] {
            color: #2C2520 !important;
        }
        html[data-custom-theme="light"] div[data-baseweb="input"] > div,
        html[data-custom-theme="light"] div[data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            color: #2C2520 !important;
            border: 1px solid #DFD3C3 !important;
        }
        html[data-custom-theme="light"] div[data-baseweb="input"] input {
            color: #2C2520 !important;
            -webkit-text-fill-color: #2C2520 !important;
        }

        /* === 2. 深色模式（溫潤暖石板灰 #2B2927，層次分明不死黑） === */
        html[data-custom-theme="dark"] .stApp {
            background-color: #2B2927 !important;
            color: #F5F3F0 !important;
        }
        html[data-custom-theme="dark"] header[data-testid="stHeader"] {
            background-color: transparent !important;
        }
        html[data-custom-theme="dark"] [data-testid="stSidebar"] {
            background-color: #35322F !important;
        }
        html[data-custom-theme="dark"] h1,
        html[data-custom-theme="dark"] h2,
        html[data-custom-theme="dark"] h3,
        html[data-custom-theme="dark"] h4,
        html[data-custom-theme="dark"] p,
        html[data-custom-theme="dark"] label,
        html[data-custom-theme="dark"] [data-testid="stMetricValue"],
        html[data-custom-theme="dark"] [data-testid="stMetricLabel"] {
            color: #F5F3F0 !important;
        }
        html[data-custom-theme="dark"] div[data-baseweb="input"] > div,
        html[data-custom-theme="dark"] div[data-baseweb="select"] > div {
            background-color: #3C3935 !important;
            color: #F5F3F0 !important;
            border: 1px solid #635E57 !important;
        }
        html[data-custom-theme="dark"] div[data-baseweb="input"] input {
            color: #F5F3F0 !important;
            -webkit-text-fill-color: #F5F3F0 !important;
        }
        html[data-custom-theme="dark"] .stButton > button[kind="secondary"] {
            background-color: #3C3935 !important;
            color: #F5F3F0 !important;
            border: 1px solid #635E57 !important;
        }
        html[data-custom-theme="dark"] .stButton > button[kind="secondary"]:hover {
            border-color: #F39C12 !important;
            color: #FDEBD0 !important;
        }

        /* === 3. 共通按鈕與 RWD 版面優化 === */
        .stButton > button[kind="primary"] {
            background-color: #E67E22 !important;
            border-color: #E67E22 !important;
            color: #FFFFFF !important;
        }
        .stButton > button[kind="primary"]:hover {
            background-color: #D35400 !important;
            border-color: #D35400 !important;
            color: #FFFFFF !important;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        /* 讓下拉選單項目文字在手機上也能完整顯示不截斷 */
        div[data-baseweb="select"] span {
            white-space: normal !important;
            line-height: 1.4 !important;
        }
    </style>
""", unsafe_allow_html=True)

# 注入精準亮度偵測器：直接讀取 Streamlit 原生背景顏色亮度，手動或系統切換 100% 同步
components.html("""
    <script>
    const parentDoc = window.parent.document;
    function syncCustomTheme() {
        const appEl = parentDoc.querySelector('.stApp');
        if (!appEl) return;

        // 暫時移除自訂屬性以讀取 Streamlit 原生渲染的實際背景色
        const prev = parentDoc.documentElement.getAttribute('data-custom-theme');
        parentDoc.documentElement.removeAttribute('data-custom-theme');
        const bgColor = window.parent.getComputedStyle(appEl).backgroundColor;

        const rgb = bgColor.match(/\\d+/g);
        if (rgb && rgb.length >= 3) {
            // 計算背景亮度 (0~255)，小於 128 代表 Streamlit 目前處於深色模式
            const brightness = (parseInt(rgb[0]) * 299 + parseInt(rgb[1]) * 587 + parseInt(rgb[2]) * 114) / 1000;
            const targetTheme = brightness < 128 ? 'dark' : 'light';
            parentDoc.documentElement.setAttribute('data-custom-theme', targetTheme);
        } else if (prev) {
            parentDoc.documentElement.setAttribute('data-custom-theme', prev);
        }
    }
    syncCustomTheme();
    setInterval(syncCustomTheme, 300);
    </script>
""", height=0, width=0)

# 2. 初始化系統記憶狀態（含 8 家北科大周邊真實店家，共 110 道餐點）
if "meals_db" not in st.session_state:
    st.session_state.meals_db = [
        # === 1. 銀記手擀刀切牛肉麵（光華商圈） ===
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 蛋炒飯", "價格": 80, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 肉絲炒飯", "價格": 100, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 火腿炒飯", "價格": 100, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 素炒飯", "價格": 110, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 牛肉炒飯", "價格": 120, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 雪菜肉絲炒飯", "價格": 120, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 肉絲炒麵", "價格": 120, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 素炒麵", "價格": 120, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 蝦仁炒飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 咖哩肉絲炒飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 雪菜牛肉炒飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 黑胡椒(牛肉/肉絲)炒飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 黑胡椒(牛肉/肉絲)燴飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 沙茶(牛肉/肉絲)沙茶", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 牛肉炒麵", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 什錦炒麵", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 什錦燴飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 福建海鮮燴飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 滑蛋(牛肉/肉絲/蝦仁)燴飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 青椒(牛肉/肉絲)炒飯", "價格": 140, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 咖哩牛肉炒飯", "價格": 140, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 鳳梨蝦仁炒飯", "價格": 140, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 咖哩(牛肉/肉絲)炒麵", "價格": 140, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 沙茶(牛肉/肉絲)炒麵", "價格": 140, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},
        {"店家與餐點": "銀記手擀刀切牛肉麵 - 雪菜(牛肉/肉絲)炒麵", "價格": 140, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄17號"},

        # === 2. 程家麵館（忠孝東路217巷） ===
        {"店家與餐點": "程家麵館 - 魯肉飯", "價格": 35, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 沙茶湯麵", "價格": 50, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 炸醬麵", "價格": 50, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 麻醬麵", "價格": 50, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 肉醬麵", "價格": 50, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 沙茶乾麵", "價格": 50, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 紅油抄手", "價格": 50, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 榨菜肉絲麵", "價格": 60, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 餛飩麵", "價格": 60, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 蛋包麵", "價格": 60, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 雙醬麵", "價格": 60, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 貢丸麵", "價格": 65, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 海鮮烏龍麵", "價格": 80, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 肝連肉麵", "價格": 80, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 豬肝麵", "價格": 80, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 海鮮粥", "價格": 80, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},
        {"店家與餐點": "程家麵館 - 紅油抄手麵", "價格": 80, "時段": "午餐 / 晚餐", "區域": "忠孝東路217巷", "店家地址": "臺北市大安區忠孝東路三段217巷4弄2號"},

        # === 3. 肉肚烤肉飯（八德路二段巷弄） ===
        {"店家與餐點": "肉肚烤肉飯 - 烤杏鮑菇飯", "價格": 99, "時段": "午餐 / 晚餐", "區域": "八德路二段巷弄", "店家地址": "臺北市大安區八德路二段10巷47號"},
        {"店家與餐點": "肉肚烤肉飯 - 烤雞腿飯", "價格": 129, "時段": "午餐 / 晚餐", "區域": "八德路二段巷弄", "店家地址": "臺北市大安區八德路二段10巷47號"},
        {"店家與餐點": "肉肚烤肉飯 - 香酥椒麻無骨雞腿飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "八德路二段巷弄", "店家地址": "臺北市大安區八德路二段10巷47號"},
        {"店家與餐點": "肉肚烤肉飯 - 香酥雞排飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "八德路二段巷弄", "店家地址": "臺北市大安區八德路二段10巷47號"},
        {"店家與餐點": "肉肚烤肉飯 - 牛五花飯", "價格": 135, "時段": "午餐 / 晚餐", "區域": "八德路二段巷弄", "店家地址": "臺北市大安區八德路二段10巷47號"},
        {"店家與餐點": "肉肚烤肉飯 - 台灣鯛魚排飯", "價格": 139, "時段": "午餐 / 晚餐", "區域": "八德路二段巷弄", "店家地址": "臺北市大安區八德路二段10巷47號"},
        {"店家與餐點": "肉肚烤肉飯 - 香酥塔塔魚排飯", "價格": 139, "時段": "午餐 / 晚餐", "區域": "八德路二段巷弄", "店家地址": "臺北市大安區八德路二段10巷47號"},
        {"店家與餐點": "肉肚烤肉飯 - 骰子牛飯", "價格": 149, "時段": "午餐 / 晚餐", "區域": "八德路二段巷弄", "店家地址": "臺北市大安區八德路二段10巷47號"},
        {"店家與餐點": "肉肚烤肉飯 - 板腱牛飯", "價格": 159, "時段": "午餐 / 晚餐", "區域": "八德路二段巷弄", "店家地址": "臺北市大安區八德路二段10巷47號"},

        # === 4. 福州麵館（建國南路一段） ===
        {"店家與餐點": "福州麵館 - 蛋炒飯", "價格": 90, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 蔥花蛋炒飯", "價格": 95, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 咖哩蛋炒飯", "價格": 95, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 火腿蛋炒飯", "價格": 100, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 菜脯蛋炒飯", "價格": 100, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 福州炒麵", "價格": 100, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 肉絲蛋炒飯", "價格": 110, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 蔬菜蛋炒飯", "價格": 110, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 肉絲炒麵", "價格": 110, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 豬肝炒麵", "價格": 110, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 花枝炒麵", "價格": 110, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 韓式泡菜炒飯", "價格": 115, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 黃金香腸炒飯", "價格": 115, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 福州蛋炒飯", "價格": 115, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 沙茶蛋炒飯", "價格": 120, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 辣味肉絲蛋炒飯", "價格": 120, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 番茄肉絲蛋炒飯", "價格": 120, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 牛肉炒麵", "價格": 120, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 蝦仁炒麵", "價格": 120, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 牛肉蛋炒飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},
        {"店家與餐點": "福州麵館 - 蝦仁蛋炒飯", "價格": 130, "時段": "午餐 / 晚餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段42號"},

        # === 5. 包子商行（建國南路一段） ===
        {"店家與餐點": "包子商行 - 黑糖饅頭", "價格": 25, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 鮮奶饅頭", "價格": 25, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 乳酪饅頭", "價格": 35, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 原味肉包", "價格": 35, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 辣味肉包", "價格": 35, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 香菇高麗菜包", "價格": 35, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 黃金起司包", "價格": 35, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 芝麻包", "價格": 35, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 蛋黃肉包", "價格": 40, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 肉包+豆漿套餐", "價格": 60, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},
        {"店家與餐點": "包子商行 - 蛋黃肉包+錫蘭紅茶套餐", "價格": 65, "時段": "早餐 / 午餐", "區域": "建國南路一段", "店家地址": "臺北市大安區建國南路一段34號"},

        # === 6. 金湘台灣小吃（光華商圈） ===
        {"店家與餐點": "金湘台灣小吃 - 魯肉飯（小）", "價格": 40, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},
        {"店家與餐點": "金湘台灣小吃 - 雞肉飯（小）", "價格": 50, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},
        {"店家與餐點": "金湘台灣小吃 - 魯肉飯（加大）", "價格": 55, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},
        {"店家與餐點": "金湘台灣小吃 - 雞魯飯（小）", "價格": 60, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},
        {"店家與餐點": "金湘台灣小吃 - 雞肉飯（加大）", "價格": 65, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},
        {"店家與餐點": "金湘台灣小吃 - 雞魯飯（加大）", "價格": 75, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},
        {"店家與餐點": "金湘台灣小吃 - 排骨酥麵", "價格": 95, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},
        {"店家與餐點": "金湘台灣小吃 - 苦瓜排骨麵", "價格": 95, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},
        {"店家與餐點": "金湘台灣小吃 - 排骨酥麵（加麵）", "價格": 115, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},
        {"店家與餐點": "金湘台灣小吃 - 苦瓜排骨麵（加麵）", "價格": 115, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區新生南路一段14號1樓"},

        # === 7. 蔣老爹麵食忠孝新生店（光華商圈） ===
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 麻醬麵（細麵）", "價格": 60, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 魯肉麵（細麵）", "價格": 60, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 香蔥乾拌麵", "價格": 70, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 紅油抄手（一份6顆）", "價格": 80, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 梨山高麗菜水餃（10顆）", "價格": 80, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 牛油手工家常麵", "價格": 85, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 北方炸醬麵", "價格": 90, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 牛霸王牛肉湯麵", "價格": 100, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 牛肉湯餃（7顆）", "價格": 110, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 牛肉香辣乾拌麵", "價格": 150, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 蘭州紅燒牛五花麵", "價格": 180, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 蔥香番茄牛五花麵", "價格": 190, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},
        {"店家與餐點": "蔣老爹麵食忠孝新生店 - 牛霸王牛肉麵", "價格": 200, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區臨沂街3巷19號"},

        # === 8. 雞肉本家 光華店（光華商圈） ===
        {"店家與餐點": "雞肉本家 光華店 - 雙拼雞肉飯", "價格": 100, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄22號"},
        {"店家與餐點": "雞肉本家 光華店 - 招牌雞肉飯", "價格": 125, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄22號"},
        {"店家與餐點": "雞肉本家 光華店 - 獅子頭飯", "價格": 125, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄22號"},
        {"店家與餐點": "雞肉本家 光華店 - 醬燒雞肉飯", "價格": 145, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄22號"},
        {"店家與餐點": "雞肉本家 光華店 - 雙蛋獅子頭飯", "價格": 145, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄22號"},
        {"店家與餐點": "雞肉本家 光華店 - 獅子頭雞肉飯", "價格": 165, "時段": "午餐 / 晚餐", "區域": "光華商圈", "店家地址": "臺北市中正區八德路一段82巷9弄22號"},
    ]

if "history" not in st.session_state:
    st.session_state.history = []

if "candidate_meal" not in st.session_state:
    st.session_state.candidate_meal = None

AREA_OPTIONS = ["光華商圈", "忠孝東路217巷", "建國南路一段", "八德路二段巷弄", "校內學餐", "其他區域"]

# ==========================================
# 左側邊欄：新增自訂餐點
# ==========================================
with st.sidebar:
    st.header("➕ 新增自訂餐點")
    st.caption("發現北科大附近有新的平價美食？隨時手動加入推薦清單！")
    with st.form("add_meal_form", clear_on_submit=True):
        custom_name = st.text_input("店家與餐點名稱", placeholder="例如：校門口早餐店 - 鮪魚蛋餅")
        custom_price = st.number_input("餐點價格（元）", min_value=1, max_value=1000, value=60, step=1, format="%d")
        custom_types = st.multiselect(
            "適合用餐時段（可複選）",
            ["早餐", "午餐", "晚餐"],
            default=["午餐", "晚餐"],
            placeholder="請選擇一個或多個時段"
        )
        custom_area = st.selectbox("所在覓食區域", AREA_OPTIONS)
        custom_addr = st.text_input("店家地址（選填）", placeholder="例如：臺北市大安區忠孝東路三段...")
        
        submitted = st.form_submit_button("加入推薦資料庫", use_container_width=True)
        if submitted:
            if custom_name.strip() == "":
                st.warning("⚠️ 請輸入店家與餐點名稱再送出喔！")
            elif len(custom_types) == 0:
                st.warning("⚠️ 請至少選擇一個用餐時段喔！")
            else:
                st.session_state.meals_db.append({
                    "店家與餐點": custom_name.strip(),
                    "價格": int(custom_price),
                    "時段": " / ".join(custom_types),
                    "區域": custom_area,
                    "店家地址": custom_addr.strip() if custom_addr.strip() else "使用者自訂地點"
                })
                st.success(f"已成功將「{custom_name}」加入推薦池！")
                st.rerun()

# ==========================================
# 主畫面區：第一眼就能直接輸入今日總預算！
# ==========================================
st.title("🍱 大學生省錢吃飯推薦系統")
st.markdown("專為**國立臺北科技大學學生**打造的智慧餐費管家 —— 解決每天不知道吃什麼的煩惱，告別月底吃土危機！ *(第一組：我要吃貢丸)*")

st.divider()

# 頂部三欄：左邊直接輸入今日總預算（支援長按連按），中間顯示已花費，右邊顯示剩餘預算
col_m1, col_m2, col_m3 = st.columns([1.1, 1, 1])
with col_m1:
    total_budget = st.number_input(
        "💰 設定今日餐費總預算（元）",
        min_value=0,
        max_value=2000,
        value=100,
        step=1,
        format="%d",
        help="請直接輸入整數金額，或長按右側 - / + 按鈕連續加減 1 元"
    )
    # 注入 JavaScript 讓原生 - / + 按鈕支援長按連續加減
    components.html("""
        <script>
        const doc = window.parent.document;
        let holdTimer = null;
        let repeatInterval = null;

        function bindLongPress() {
            const buttons = doc.querySelectorAll('div[data-testid="stNumberInput"] button');
            buttons.forEach(btn => {
                if (btn.dataset.longPressBound) return;
                btn.dataset.longPressBound = "true";

                const startHold = () => {
                    holdTimer = setTimeout(() => {
                        repeatInterval = setInterval(() => {
                            btn.click();
                        }, 80);
                    }, 350);
                };
                const stopHold = () => {
                    clearTimeout(holdTimer);
                    clearInterval(repeatInterval);
                };

                btn.addEventListener('mousedown', startHold);
                btn.addEventListener('touchstart', startHold, {passive: true});
                btn.addEventListener('mouseup', stopHold);
                btn.addEventListener('mouseleave', stopHold);
                btn.addEventListener('touchend', stopHold);
            });
        }
        setInterval(bindLongPress, 500);
        </script>
    """, height=0, width=0)

# 即時計算已花費與剩餘預算
spent_money = sum(int(item["價格"]) for item in st.session_state.history)
remaining_budget = int(total_budget) - spent_money

with col_m2:
    st.metric(
        label="🧾 今日已花費金額",
        value=f"{spent_money} 元",
        delta=f"已支出 {spent_money} 元" if spent_money > 0 else "尚未消費",
        delta_color="inverse"
    )
with col_m3:
    st.metric(label="👛 目前剩餘可用預算", value=f"{remaining_budget} 元")

st.divider()

# 兩欄式主操作版面
left_col, right_col = st.columns([1.25, 1])

with left_col:
    st.subheader("🎯 幫我決定下一餐")
    
    # 篩選條件
    f_col1, f_col2 = st.columns(2)
    with f_col1:
        selected_type = st.selectbox("一、選擇用餐時段", ["不限時段", "早餐", "午餐", "晚餐"])
    with f_col2:
        selected_area = st.selectbox("二、選擇覓食區域", ["不限區域"] + AREA_OPTIONS)

    # 嚴格過濾：只保留「價格 <= 目前剩餘預算」的餐點
    filtered_meals = [
        m for m in st.session_state.meals_db
        if int(m["價格"]) <= remaining_budget
        and (selected_type == "不限時段" or selected_type in m["時段"])
        and (selected_area == "不限區域" or m["區域"] == selected_area)
    ]

    st.caption(f"🔍 目前剩餘預算 **{remaining_budget} 元** 內，共有 **{len(filtered_meals)}** 項符合條件的餐點可選")

    # 方式 A：隨機抽一餐看看（不直接扣款）
    if st.button("🎲 幫我隨機推薦一餐（不喜歡可重抽）", type="primary", use_container_width=True):
        if len(filtered_meals) == 0:
            st.session_state.candidate_meal = "EMPTY"
        else:
            if len(filtered_meals) > 1 and isinstance(st.session_state.candidate_meal, dict):
                others = [m for m in filtered_meals if m["店家與餐點"] != st.session_state.candidate_meal["店家與餐點"]]
                st.session_state.candidate_meal = random.choice(others)
            else:
                st.session_state.candidate_meal = random.choice(filtered_meals)

    # 顯示候選餐點卡片，讓使用者決定「吃這餐」或「換一項」
    cand = st.session_state.candidate_meal
    if cand == "EMPTY":
        st.error("😭 **預算不足！** 目前剩餘預算無法購買符合條件的餐點，建議前往超商尋找友善食光即期優惠，或調高上方總預算與放寬條件！")
    elif isinstance(cand, dict):
        if int(cand["價格"]) > remaining_budget:
            st.warning(f"⚠️ 剛抽中的「{cand['店家與餐點']}（{cand['價格']}元）」已超過目前剩餘預算（{remaining_budget}元），請重新抽取喔！")
        else:
            st.success(
                f"🎉 **系統為你推薦：**\n\n"
                f"### 🍽️ {cand['店家與餐點']}\n"
                f"* **餐點價格：** {cand['價格']} 元\n"
                f"* **適用時段：** {cand['時段']} ｜ 區域：{cand['區域']}\n"
                f"* **店家地址：** 📍 {cand['店家地址']}"
            )
            btn_c1, btn_c2 = st.columns(2)
            with btn_c1:
                if st.button("✅ 決定吃這餐！（確認記帳並扣款）", type="primary", use_container_width=True):
                    recorded_type = selected_type if selected_type != "不限時段" else cand["時段"]
                    st.session_state.history.append({
                        "消費時間": datetime.now().strftime("%H:%M"),
                        "店家與餐點": cand["店家與餐點"],
                        "用餐時段": recorded_type,
                        "價格": int(cand["價格"])
                    })
                    st.session_state.candidate_meal = None
                    st.rerun()
            with btn_c2:
                if st.button("🔄 不想吃這個，換推薦別項", use_container_width=True):
                    if len(filtered_meals) > 1:
                        others = [m for m in filtered_meals if m["店家與餐點"] != cand["店家與餐點"]]
                        st.session_state.candidate_meal = random.choice(others)
                    else:
                        st.toast("目前符合條件的只有這一項喔！")
                    st.rerun()

    st.divider()

    # 方式 B：手動自行決定下拉選單（全寬排列＋精簡標籤，手機與電腦皆完整顯示）
    st.markdown("#### 👆 或是自己從預算內清單直接挑選：")
    if len(filtered_meals) > 0:
        def format_meal_label(m):
            short_name = (
                m["店家與餐點"]
                .replace("銀記手擀刀切牛肉麵", "銀記牛肉麵")
                .replace("蔣老爹麵食忠孝新生店", "蔣老爹麵食")
                .replace("雞肉本家 光華店", "雞肉本家")
            )
            return f"{m['價格']}元｜{short_name}"

        meal_labels = [format_meal_label(m) for m in filtered_meals]
        chosen_idx = st.selectbox(
            "自行選擇餐點",
            range(len(filtered_meals)),
            format_func=lambda i: meal_labels[i],
            label_visibility="collapsed"
        )
        preview_meal = filtered_meals[chosen_idx]
        st.caption(f"📍 {preview_meal['區域']}（{preview_meal['店家地址']}）")

        if st.button("📝 選這餐並記帳", use_container_width=True):
            picked = filtered_meals[chosen_idx]
            recorded_type = selected_type if selected_type != "不限時段" else picked["時段"]
            st.session_state.history.append({
                "消費時間": datetime.now().strftime("%H:%M"),
                "店家與餐點": picked["店家與餐點"],
                "用餐時段": recorded_type,
                "價格": int(picked["價格"])
            })
            st.session_state.candidate_meal = None
            st.rerun()
    else:
        st.caption("目前剩餘預算下已無可手動挑選的餐點。")

with right_col:
    st.subheader("📒 今日餐費支出紀錄")
    
    if len(st.session_state.history) == 0:
        st.info("目前還沒有任何消費紀錄。抽中或手動挑選餐點後，就會自動記錄在這裡。")
    else:
        df_history = pd.DataFrame(st.session_state.history)
        st.dataframe(df_history, use_container_width=True, hide_index=True)
        
        if st.button("🗑️ 清空今日紀錄（重新計算預算）", use_container_width=True):
            st.session_state.history = []
            st.session_state.candidate_meal = None
            st.rerun()