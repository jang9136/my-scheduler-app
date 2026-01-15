import streamlit as st
import db_manager as db
from datetime import datetime
import pandas as pd
from streamlit_calendar import calendar

# Page Configuration
st.set_page_config(
    page_title="1인 기업가 일정관리",
    page_icon="📅",
    layout="wide"
)

# Custom CSS for Deep Blue & White Theme + Card UI
st.markdown("""
    <style>
    /* Main Background */
    .stApp {
        background-color: #F5F7FA;
        color: #333333;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E0E0E0;
    }
    
    /* Headers */
    .main-header {
        font-size: 2.2rem;
        color: #003366;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #003366;
        font-weight: 600;
        margin-top: 1rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #003366;
        padding-bottom: 0.5rem;
        display: inline-block;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        color: #003366;
    }
    [data-testid="stMetricLabel"] {
        font-size: 1rem;
        color: #666666;
    }
    
    /* Buttons */
    .stButton>button {
        background-color: #003366;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.6rem 1.2rem;
        font-weight: 600;
        width: 100%;
        margin-top: 1rem;
    }
    .stButton>button:hover {
        background-color: #004080;
    }
    
    /* Schedule Card */
    .schedule-card {
        background-color: white;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border-left: 5px solid #003366;
        transition: transform 0.2s;
    }
    .schedule-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.1);
    }
    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
    }
    .card-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #1a1a1a;
    }
    .card-meta {
        color: #555;
        font-size: 0.95rem;
        display: flex;
        gap: 15px;
        margin-top: 5px;
    }
    
    /* Badges */
    .badge {
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 700;
        color: white;
    }
    .badge-high { background-color: #E74C3C; }
    .badge-medium { background-color: #F1C40F; color: #333; }
    .badge-low { background-color: #2ECC71; }
    </style>
    """, unsafe_allow_html=True)

def main():
    # Initialize Database
    db.init_db()

    # --- Sidebar: Form ---
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/2693/2693507.png", width=60)
        st.markdown('<h2 style="color:#003366; margin-top:0;">일정 등록</h2>', unsafe_allow_html=True)
        st.markdown("---")
        
        with st.form("schedule_form", clear_on_submit=True):
            title = st.text_input("일정 제목", placeholder="예: 클라이언트 미팅")
            date = st.date_input("날짜", min_value=datetime.today())
            time = st.time_input("시간", step=1800)
            importance = st.selectbox("중요도", ["High", "Medium", "Low"])
            
            submitted = st.form_submit_button("일정 추가하기")
            if submitted:
                if title:
                    db.add_schedule(title, date, time, importance)
                    st.toast("✅ 일정이 등록되었습니다!", icon="📅")
                    st.rerun() # Refresh immediately
                else:
                    st.warning("⚠️ 일정 제목을 입력해주세요.")

    # --- Main Area ---
    # Header
    st.markdown('<div class="main-header">📅 1인 기업가 일정관리</div>', unsafe_allow_html=True)
    
    # Load Data
    df = db.get_schedules()
    
    # TABS
    tab1, tab2 = st.tabs(["📊 대시보드", "🗓️ 월간 달력"])
    
    # --- Tab 1: Dashboard ---
    with tab1:
        st.markdown('<div class="sub-header">내 비즈니스 현황</div>', unsafe_allow_html=True)
        
        # Metrics
        if not df.empty:
            total_schedules = len(df)
            today_str = datetime.today().strftime('%Y-%m-%d')
            today_count = len(df[df['date'] == today_str])
            high_priority_count = len(df[df['importance'] == 'High'])
            
            m1, m2, m3 = st.columns(3)
            m1.metric("오늘의 일정", f"{today_count}건", delta=f"전체 {total_schedules}건 중")
            m2.metric("중요(High) 일정", f"{high_priority_count}건", delta_color="inverse")
            m3.metric("남은 일정", f"{total_schedules}건")
            st.markdown("---")
        else:
            st.info("👈 왼쪽 사이드바에서 첫 일정을 등록해보세요!")

        # Schedule List
        st.markdown('<div class="sub-header">📋 일정 리스트</div>', unsafe_allow_html=True)
        if not df.empty:
            for index, row in df.iterrows():
                imp = row['importance']
                badge_class = f"badge-{imp.lower()}"
                time_obj = datetime.strptime(row['time'], "%H:%M:%S").strftime("%H:%M")
                
                st.markdown(f"""
                <div class="schedule-card">
                    <div class="card-header">
                        <div class="card-title">{row['title']}</div>
                        <div class="badge {badge_class}">{imp}</div>
                    </div>
                    <div class="card-meta">
                        <span>📅 {row['date']}</span>
                        <span>⏰ {time_obj}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Edit/Delete Expander
                with st.expander("⚙️ 수정/삭제"):
                    with st.form(key=f"edit_form_{row['id']}"):
                        u_title = st.text_input("제목", value=row['title'])
                        
                        c1, c2 = st.columns(2)
                        with c1:
                            u_date = st.date_input("날짜", value=datetime.strptime(row['date'], '%Y-%m-%d'))
                        with c2:
                            u_time = st.time_input("시간", value=datetime.strptime(row['time'], '%H:%M:%S').time())
                            
                        u_importance = st.selectbox("중요도", ["High", "Medium", "Low"], index=["High", "Medium", "Low"].index(row['importance']))
                        
                        if st.form_submit_button("수정 완료"):
                            db.update_schedule(row['id'], u_title, u_date, u_time, u_importance)
                            st.toast("✅ 일정이 수정되었습니다.")
                            st.rerun()
                    
                    if st.button("🗑️ 삭제하기", key=f"del_{row['id']}", type="primary"):
                        db.delete_schedule(row['id'])
                        st.toast("🗑️ 일정이 삭제되었습니다.")
                        st.rerun()
        else:
             st.markdown("""
            <div style="text-align: center; padding: 50px; color: #888;">
                <h3>등록된 일정이 없습니다.</h3>
            </div>
            """, unsafe_allow_html=True)

    # --- Tab 2: Calendar ---
    with tab2:
        st.markdown('<div class="sub-header">🗓️ 월간 스케줄</div>', unsafe_allow_html=True)
        
        # Calendar Options - FullCalendar standard
        calendar_options = {
            "headerToolbar": {
                "left": "today prev,next",
                "center": "title",
                "right": "dayGridMonth,timeGridWeek,timeGridDay"
            },
            "initialView": "dayGridMonth",
            "navLinks": True,
            "selectable": True,
            "editable": True,
        }

        # Events Data Preparation
        events = []
        if not df.empty:
            category_colors = {
                "High": "#E74C3C",   # Red
                "Medium": "#F1C40F", # Orange
                "Low": "#2ECC71"     # Green
            }
            
            for index, row in df.iterrows():
                # Ensure date and time are strings and formatted correctly
                date_str = str(row['date'])
                time_str = str(row['time'])
                
                # ISO 8601 format: YYYY-MM-DDTHH:MM:SS
                start_iso = f"{date_str}T{time_str}"
                
                event = {
                    "title": row['title'],
                    "start": start_iso,
                    # "allDay": False, # Explicitly say it's timed
                    "backgroundColor": category_colors.get(row['importance'], "#3788d8"),
                    "borderColor": category_colors.get(row['importance'], "#3788d8"),
                    "textColor": "#FFFFFF",
                    "extendedProps": {
                        "description": row['importance']
                    }
                }
                events.append(event)
        
        # Render Calendar
        # Key is important to force re-render when switching tabs or updating data
        calendar_component = calendar(
            events=events, 
            options=calendar_options,
            custom_css="""
            .fc-event-title {
                font-weight: bold;
            }
            """,
            key="my_calendar" 
        )
        
        # Optional: Show details of clicked event
        if calendar_component.get("eventClick"):
            st.write("선택한 일정:", calendar_component["eventClick"]["event"]["title"])

if __name__ == "__main__":
    main()
