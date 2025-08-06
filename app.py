import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# ページ設定
st.set_page_config(
    page_title="お天気コーディネーター",
    page_icon="🌤️",
    layout="wide"
)

# 日本の主要都市データ
CITIES = {
    "北海道": {"札幌": {"lat": 43.0618, "lon": 141.3545}},
    "東京都": {"東京": {"lat": 35.6762, "lon": 139.6503}},
    "大阪府": {"大阪": {"lat": 34.6937, "lon": 135.5023}},
    "愛知県": {"名古屋": {"lat": 35.1815, "lon": 136.9066}},
    "福岡県": {"福岡": {"lat": 33.5902, "lon": 130.4017}},
    "沖縄県": {"那覇": {"lat": 26.2124, "lon": 127.6809}}
}

# 年齢別服装ガイド
CLOTHING_GUIDE = {
    "低学年（1-2年生）": {
        "hot": "半袖Tシャツ、短パン、帽子",
        "warm": "長袖Tシャツ、薄手のパンツ",
        "cool": "長袖Tシャツ、ジャケット、長ズボン",
        "cold": "セーター、コート、手袋、マフラー"
    },
    "中学年（3-4年生）": {
        "hot": "半袖Tシャツ、短パン、帽子",
        "warm": "長袖Tシャツ、薄手のパンツ",
        "cool": "長袖Tシャツ、ジャケット、長ズボン",
        "cold": "セーター、コート、手袋、マフラー"
    },
    "高学年（5-6年生）": {
        "hot": "半袖Tシャツ、短パン、帽子",
        "warm": "長袖Tシャツ、薄手のパンツ",
        "cool": "長袖Tシャツ、ジャケット、長ズボン",
        "cold": "セーター、コート、手袋、マフラー"
    }
}

def get_weather_data(lat, lon, date):
    """Open-Meteo APIから天気データを取得"""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weathercode",
        "timezone": "Asia/Tokyo",
        "start_date": date,
        "end_date": date
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"天気データの取得に失敗しました: {e}")
        return None

def get_temperature_category(temp_max, temp_min):
    """気温に基づいて服装カテゴリを決定"""
    avg_temp = (temp_max + temp_min) / 2
    
    if avg_temp >= 25:
        return "hot"
    elif avg_temp >= 20:
        return "warm"
    elif avg_temp >= 10:
        return "cool"
    else:
        return "cold"

def get_weather_description(weather_code):
    """天気コードを日本語に変換"""
    weather_descriptions = {
        0: "快晴",
        1: "晴れ",
        2: "晴れ時々曇り",
        3: "曇り",
        45: "霧",
        48: "霧",
        51: "小雨",
        53: "雨",
        55: "雨",
        61: "雨",
        63: "雨",
        65: "雨",
        71: "雪",
        73: "雪",
        75: "雪",
        77: "雪",
        80: "小雨",
        81: "雨",
        82: "雨",
        85: "雪",
        86: "雪",
        95: "雷雨",
        96: "雷雨",
        99: "雷雨"
    }
    return weather_descriptions.get(weather_code, "不明")

def get_clothing_advice(temp_category, weather_code):
    """服装アドバイスを生成"""
    advice = {
        "hot": "暑い日は水分補給を忘れずに！",
        "warm": "過ごしやすい気温です",
        "cool": "少し肌寒いかもしれません",
        "cold": "寒いので暖かくして出かけましょう"
    }
    
    weather_advice = ""
    if weather_code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
        weather_advice = "雨の予報です。傘やレインコートを忘れずに！"
    elif weather_code in [71, 73, 75, 77, 85, 86]:
        weather_advice = "雪の予報です。防寒具と滑り止めの靴を！"
    
    return advice.get(temp_category, ""), weather_advice

def main():
    # ヘッダー
    st.title("🌤️ お天気コーディネーター")
    st.markdown("### 今日は何を着たらいい？天気に合わせて服装を決めよう！")
    
    # サイドバーで地域と日付を選択
    with st.sidebar:
        st.header("📍 地域と日付を選んでね")
        
        # 都道府県選択
        prefecture = st.selectbox("都道府県", list(CITIES.keys()))
        
        # 市区町村選択
        city = st.selectbox("市区町村", list(CITIES[prefecture].keys()))
        
        # 日付選択
        today = datetime.now()
        date_options = {
            "今日": today.strftime("%Y-%m-%d"),
            "明日": (today + timedelta(days=1)).strftime("%Y-%m-%d"),
            "明後日": (today + timedelta(days=2)).strftime("%Y-%m-%d")
        }
        
        selected_date_label = st.radio("日付", list(date_options.keys()))
        selected_date = date_options[selected_date_label]
        
        st.markdown("---")
        st.markdown("**使い方**")
        st.markdown("1. 地域と日付を選ぶ")
        st.markdown("2. 「天気をチェック！」ボタンを押す")
        st.markdown("3. おすすめの服装を確認する")
    
    # メインコンテンツ
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("🌤️ 天気をチェック！", type="primary"):
            # 天気データを取得
            city_data = CITIES[prefecture][city]
            weather_data = get_weather_data(city_data["lat"], city_data["lon"], selected_date)
            
            if weather_data:
                daily = weather_data["daily"]
                temp_max = daily["temperature_2m_max"][0]
                temp_min = daily["temperature_2m_min"][0]
                weather_code = daily["weathercode"][0]
                precipitation_prob = daily["precipitation_probability_max"][0]
                
                # 天気情報を表示
                st.header(f"📅 {selected_date_label}の天気予報")
                
                # 天気カード
                weather_col1, weather_col2, weather_col3 = st.columns(3)
                
                with weather_col1:
                    st.metric("🌡️ 最高気温", f"{temp_max}°C")
                
                with weather_col2:
                    st.metric("🌡️ 最低気温", f"{temp_min}°C")
                
                with weather_col3:
                    st.metric("🌧️ 降水確率", f"{precipitation_prob}%")
                
                # 天気の説明
                weather_desc = get_weather_description(weather_code)
                st.info(f"**天気**: {weather_desc}")
                
                # 服装提案
                st.header("👕 おすすめの服装")
                
                temp_category = get_temperature_category(temp_max, temp_min)
                clothing_advice, weather_advice = get_clothing_advice(temp_category, weather_code)
                
                # 年齢別服装提案
                for age_group, clothing in CLOTHING_GUIDE.items():
                    with st.expander(f"📚 {age_group}"):
                        st.markdown(f"**おすすめ**: {clothing[temp_category]}")
                        st.markdown(f"**アドバイス**: {clothing_advice}")
                        if weather_advice:
                            st.markdown(f"**注意**: {weather_advice}")
                
                # 詳細アドバイス
                st.header("💡 今日のポイント")
                
                advice_col1, advice_col2 = st.columns(2)
                
                with advice_col1:
                    st.markdown("**持ち物チェック**")
                    if temp_category == "hot":
                        st.markdown("- 水筒（水分補給）")
                        st.markdown("- 帽子")
                        st.markdown("- 日焼け止め")
                    elif temp_category == "cold":
                        st.markdown("- 手袋")
                        st.markdown("- マフラー")
                        st.markdown("- 温かい飲み物")
                    else:
                        st.markdown("- 水筒")
                        st.markdown("- 軽い上着")
                
                with advice_col2:
                    st.markdown("**注意事項**")
                    if weather_code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
                        st.markdown("- 傘を忘れずに")
                        st.markdown("- 長靴を検討")
                        st.markdown("- 濡れても大丈夫な靴")
                    elif weather_code in [71, 73, 75, 77, 85, 86]:
                        st.markdown("- 滑り止めの靴")
                        st.markdown("- 防寒具")
                        st.markdown("- 手袋")
                    else:
                        st.markdown("- 天気に応じて調整")
                        st.markdown("- 体調管理")
    
    with col2:
        st.header("📊 気温チャート")
        
        # サンプルデータで気温チャートを作成
        if 'weather_data' in locals():
            hours = list(range(24))
            temps = [temp_min + (temp_max - temp_min) * 0.5 * (1 + 0.5 * (h - 12) / 12) for h in hours]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=hours,
                y=temps,
                mode='lines+markers',
                name='気温',
                line=dict(color='red', width=3),
                marker=dict(size=8)
            ))
            
            fig.update_layout(
                title="24時間の気温変化",
                xaxis_title="時間",
                yaxis_title="気温 (°C)",
                height=300
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        st.markdown("**💡 豆知識**")
        st.markdown("- 気温は朝と夜で大きく変わることがあります")
        st.markdown("- 雨の日は気温が下がりやすいです")
        st.markdown("- 風が強い日は体感温度が下がります")

if __name__ == "__main__":
    main() 