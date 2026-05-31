import streamlit as st
import datetime
import re
from collections import defaultdict

# 1. 페이지 설정 및 디자인
st.set_page_config(page_title="ACT 충동 조절 일기장", page_icon="🧠", layout="wide")

st.title("🧠 충동 조절 일기장")
st.markdown("""
현재 마주한 감정과 충동을 관찰하고 문장과 자신을 분리하는 연습을 시작합니다.
질문에 답하며 전전두엽을 활성화해 보세요.
""")
st.divider()

# 탭 생성
tab1, tab2 = st.tabs(["📝 입력하기", "📊 기록 조회"])

# 2. 3세대 ACT 기반 질문 세트 정의
act_questions = [
    "Q1. 지금 마음속에서 소용돌이치는 충동이나 감정에 '이름(라벨)'을 붙여 가만히 적어보세요. (예: '게임하고 싶은 마음', '불안감')",
    "Q2. 그 충동을 억누르려 하지 말고, 몸 어디에서 어떤 느낌으로 존재하는지 관찰하여 설명해보세요.",
    "Q3. '나는 [충동]이라는 생각을 가지고 있구나'라고 문장을 바꾸어 적으며, 생각과 나를 분리해봅니다.",
    "Q4. 이 충동이 지나갈 때까지 지금 당장 내가 가치 있게 여길 수 있는 작은 행동(대안 활동)은 무엇인가요?"
]

# 3. diary.txt 파일 파싱 함수
def parse_diary_file():
    """diary.txt 파일을 읽어 월별로 정리된 데이터 반환"""
    try:
        with open("diary.txt", "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        return {}
    
    # 엔트리별로 분리 (구분선 기준)
    entries = re.split(r"={60}\n\n", content)
    
    monthly_data = defaultdict(list)
    
    for entry in entries:
        if not entry.strip():
            continue
        
        # 날짜와 충동 유형 추출
        header_match = re.search(r"\[ACT 충동 조절 일기\] 일시: (\d{4})-(\d{2})-(\d{2}) \| 유형: (.+?)\n", entry)
        if not header_match:
            continue
        
        year, month, day, impulse_type = header_match.groups()
        month_key = f"{year}-{month}"
        
        # 질문과 답변 추출
        qa_pairs = []
        for i, question in enumerate(act_questions, 1):
            pattern = rf"{re.escape(question)}\n▶ 답변: (.+?)\n\n"
            answer_match = re.search(pattern, entry, re.DOTALL)
            if answer_match:
                qa_pairs.append((question, answer_match.group(1).strip()))
        
        monthly_data[month_key].append({
            "date": f"{year}-{month}-{day}",
            "impulse_type": impulse_type,
            "qa_pairs": qa_pairs
        })
    
    return dict(sorted(monthly_data.items(), reverse=True))

# 4. Session state 초기화 (처음 방문 시만)
if "current_step" not in st.session_state:
    st.session_state.current_step = 0
    st.session_state.impulse_tag = ""
    st.session_state.current_date = datetime.date.today()
    st.session_state.responses = [""] * len(act_questions)
    st.session_state.setup_complete = False

# 5. TAB 1: 입력하기
with tab1:
    # 첫 번째 화면: 날짜 및 충동 유형 입력
    if st.session_state.current_step == 0:
        st.subheader("📋 시작하기")
        st.markdown("먼저 기본 정보를 입력해주세요.")
        
        col1, col2 = st.columns(2)
        with col1:
            st.session_state.current_date = st.date_input("날짜 선택", datetime.date.today())
        with col2:
            st.session_state.impulse_tag = st.text_input("현재 마주한 충동 (예: 게임, 야식, SNS)", placeholder="여기에 입력")
        
        st.divider()
        
        col1, col2 = st.columns([1, 4])
        with col2:
            if st.button("✅ 시작하기", use_container_width=True):
                if st.session_state.impulse_tag.strip():
                    st.session_state.setup_complete = True
                    st.session_state.current_step = 1
                    st.rerun()
                else:
                    st.error("⚠️ 충동 유형을 입력해주세요.")

    # 질문별 화면: 하나씩 질문에 답변하기
    elif st.session_state.current_step >= 1 and st.session_state.current_step <= len(act_questions):
        question_index = st.session_state.current_step - 1
        current_question = act_questions[question_index]
        
        st.subheader(f"질문 {st.session_state.current_step}/{len(act_questions)}")
        st.write(f"**{current_question}**")
        st.divider()
        
        # 텍스트 입력 (항상 빈 상태로 표시)
        response = st.text_area(
            "답변 입력",
            value="",
            height=200,
            label_visibility="collapsed",
            key=f"response_{st.session_state.current_step}"
        )
        
        # 세션 상태에 항상 업데이트 (값이 있든 없든 저장)
        st.session_state.responses[question_index] = response
        
        st.divider()
        
        # 네비게이션 버튼
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.session_state.current_step > 1:
                if st.button("⬅️ 이전", use_container_width=True):
                    st.session_state.current_step -= 1
                    st.rerun()
            else:
                st.write("")
        
        with col3:
            button_label = "✅ 제출 및 저장" if st.session_state.current_step == len(act_questions) else "다음 ➡️"
            if st.button(button_label, use_container_width=True, type="primary"):
                if st.session_state.responses[question_index].strip():
                    if st.session_state.current_step == len(act_questions):
                        st.session_state.current_step = len(act_questions) + 1
                        st.rerun()
                    else:
                        # 다음 질문의 답변 필드 초기화
                        next_index = st.session_state.current_step
                        st.session_state.responses[next_index] = ""
                        st.session_state.current_step += 1
                        st.rerun()
                else:
                    st.error("⚠️ 이 질문에 대한 답변을 입력해주세요.")

    # 완료 화면: 저장 및 완료
    elif st.session_state.current_step == len(act_questions) + 1:
        # 데이터 저장
        log_entry = "============================================================\n"
        log_entry += f"[ACT 충동 조절 일기] 일시: {st.session_state.current_date} | 유형: {st.session_state.impulse_tag}\n"
        log_entry += "------------------------------------------------------------\n"
        for i in range(len(act_questions)):
            log_entry += f"{act_questions[i]}\n"
            log_entry += f"▶ 답변: {st.session_state.responses[i]}\n\n"
        log_entry += "============================================================\n\n"
        
        # 파일 저장
        with open("diary.txt", "a", encoding="utf-8") as file:
            file.write(log_entry)
        
        # 완료 화면
        st.success("✅ 오늘의 충동 조절 기록이 안전하게 저장되었습니다!")
        st.balloons()
        st.info("💡 전전두엽이 활성화되었습니다. 당신의 충동은 단지 지나가는 생각일 뿐입니다.")
        
        st.divider()
        
        if st.button("🔄 새로 시작하기", use_container_width=True):
            # Session state 완전 초기화
            st.session_state.current_step = 0
            st.session_state.impulse_tag = ""
            st.session_state.current_date = datetime.date.today()
            st.session_state.responses = [""] * len(act_questions)
            st.session_state.setup_complete = False
            st.rerun()

# 6. TAB 2: 기록 조회
with tab2:
    st.subheader("📊 월별 기록 조회")
    
    # diary.txt 파일 파싱
    monthly_data = parse_diary_file()
    
    if not monthly_data:
        st.info("📭 아직 저장된 기록이 없습니다. 입력하기 탭에서 답변을 입력해주세요.")
    else:
        # 월별 선택
        months = list(monthly_data.keys())
        selected_month = st.selectbox("조회할 월을 선택하세요", months)
        
        if selected_month:
            entries = monthly_data[selected_month]
            
            st.markdown(f"### 📅 {selected_month} 기록 ({len(entries)}개)")
            st.divider()
            
            # 날짜별 기록 표시
            for idx, entry in enumerate(entries, 1):
                with st.expander(f"🔖 {entry['date']} - {entry['impulse_type']}", expanded=False):
                    for question, answer in entry['qa_pairs']:
                        st.markdown(f"**{question}**")
                        st.text(answer)
                        st.divider()
            
            # 통계 정보
            st.divider()
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("총 기록 수", len(entries))
            
            with col2:
                impulse_types = [e['impulse_type'] for e in entries]
                most_common = max(set(impulse_types), key=impulse_types.count)
                st.metric("가장 많은 충동", most_common)
            
            with col3:
                unique_impulses = len(set(impulse_types))
                st.metric("서로 다른 충동", unique_impulses)
