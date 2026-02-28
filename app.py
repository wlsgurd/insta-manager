import streamlit as st
import pandas as pd
import re
from datetime import datetime

# 페이지 설정
st.set_page_config(page_title="인스타 매니저", page_icon="📱")

# 스타일 설정 (깨짐 방지 및 디자인)
st.markdown("""
    <style>
    .main { font-family: 'Pretendard', sans-serif; }
    .stButton>button { width: 100%; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

# 데이터 로드/저장 함수 (간소화)
if 'followers' not in st.session_state:
    st.session_state.followers = {}
if 'vips' not in st.session_state:
    st.session_state.vips = []

def extract_data(raw_text):
    lines = raw_text.split('\n')
    id_pattern = re.compile(r'^[a-z0-9._]+$')
    data_dict = {}
    for i in range(len(lines)):
        line = lines[i].strip()
        if not line: continue
        parts = line.split('님의')[0].strip().split()
        if not parts: continue
        clean_id = parts[0].lower()
        if id_pattern.match(clean_id) and len(clean_id) >= 2:
            if clean_id not in ['follow', 'following', 'follower', 'remove', 'requested', '팔로우', '삭제']:
                name = "이름없음"
                if i + 1 < len(lines):
                    next_line = lines[i+1].strip()
                    if re.search(r'[가-힣]', next_line): name = next_line
                data_dict[clean_id] = name
    return data_dict

# 메인 사이드바 메뉴
menu = st.sidebar.selectbox("메뉴 선택", ["📈 변동 분석", "📂 명단 관리/검색"])

# 1. 변동 분석 페이지
if menu == "📈 변동 분석":
    st.title("📥 새 목록 분석")
    raw_input = st.text_area("인스타그램 팔로워 목록을 붙여넣으세요", height=200)
    
    if st.button("분석 시작"):
        if raw_input:
            new_data = extract_data(raw_input)
            old_ids = set(st.session_state.followers.keys())
            new_ids = set(new_data.keys())
            
            unfollowers = old_ids - new_ids
            new_followers = new_ids - old_ids
            
            col1, col2, col3 = st.columns(3)
            col1.metric("현재 팔로워", len(new_ids))
            col2.metric("언팔로우", len(unfollowers), delta=-len(unfollowers), delta_color="inverse")
            col3.metric("신규 팔로우", len(new_followers), delta=len(new_followers))
            
            if unfollowers:
                st.subheader("💔 언팔로우 명단")
                for u in unfollowers:
                    vip_tag = "🔴 [VIP] " if u in st.session_state.vips else ""
                    st.error(f"{vip_tag}{u} ({st.session_state.followers.get(u)})")
            
            if new_followers:
                st.subheader("✨ 신규 팔로워 명단")
                for n in new_followers:
                    st.success(f"[+] {n} ({new_data.get(n)})")
            
            if st.button("이 결과로 데이터 업데이트"):
                st.session_state.followers = new_data
                st.success("데이터가 업데이트되었습니다!")
        else:
            st.warning("목록을 입력해주세요.")

# 2. 명단 관리 및 검색 페이지
elif menu == "📂 명단 관리/검색":
    st.title("📂 전체 명단 관리")
    
    # 검색 옵션
    search_col1, search_col2 = st.columns([3, 1])
    with search_col1:
        keyword = st.text_input("검색어 입력 (아이디 또는 이름)")
    with search_col2:
        mode = st.radio("모드", ["정확", "추측"])
        
    # 리스트 필터링
    items = []
    for uid, name in st.session_state.followers.items():
        is_match = False
        if mode == "정확":
            if keyword.lower() in uid.lower() or keyword in name:
                is_match = True
        else:
            # 지능형 추측 (특수문자 제거 비교)
            clean_uid = re.sub(r'[^a-z0-9]', '', uid.lower())
            clean_key = re.sub(r'[^a-z0-9가-힣]', '', keyword.lower())
            if clean_key in clean_uid:
                is_match = True
        
        if not keyword or is_match:
            items.append({"아이디": uid, "이름": name, "VIP": "✅" if uid in st.session_state.vips else ""})
            
    df = pd.DataFrame(items)
    if not df.empty:
        st.table(df) # 아이폰에서 보기 좋게 표 형태로 출력
    else:
        st.write("목록이 비어있거나 검색 결과가 없습니다.")

    st.divider()
    st.subheader("특별 관리(VIP) 설정/해제")
    target_id = st.text_input("아이디 입력")
    if st.button("VIP 등록/해제 스위치"):
        if target_id in st.session_state.vips:
            st.session_state.vips.remove(target_id)
            st.info(f"{target_id} 님이 VIP에서 제외되었습니다.")
        else:
            st.session_state.vips.append(target_id)
            st.success(f"{target_id} 님이 VIP로 등록되었습니다.")