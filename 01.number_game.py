import random
import streamlit as st

# 페이지 기본 설정
st.set_page_config(
    page_title="숫자 맞추기 게임",
    page_icon="🎮",
    layout="centered",
    initial_sidebar_state="collapsed",
)


# 세션 상태 초기화 함수
def init_game(reset_best=False):
    st.session_state.secret_number = random.randint(1, 100)
    st.session_state.attempts = 0
    st.session_state.game_over = False
    st.session_state.message = None
    st.session_state.message_type = None  # 'up', 'down', 'warning'
    st.session_state.history = []
    if reset_best or "best_score" not in st.session_state:
        st.session_state.best_score = None


# 최초 세션 생성 시 초기화
if "secret_number" not in st.session_state:
    init_game()

# 1. 웰컴 메시지 & 타이틀 영역
st.title("🎮 숫자 맞추기 게임")
st.markdown(
    """
    > **환영합니다!** 1부터 100 사이의 비밀 숫자를 지정했습니다.  
    > 최소한의 시도 횟수로 정답을 맞춰 **최고 기록**에 도전해보세요! 🏆
    """
)

st.markdown("---")

# 2. 실시간 상태 메트릭 (시도 횟수 / 최고 기록)
col1, col2 = st.columns(2)
with col1:
    st.metric(label="📊 현재 시도 횟수", value=f"{st.session_state.attempts}회")
with col2:
    best_val = (
        f"{st.session_state.best_score}회"
        if st.session_state.best_score is not None
        else "-"
    )
    st.metric(label="🏆 최고 기록", value=best_val)

st.markdown("---")


# 3. 추측 처리 로직
def handle_guess():
    guess = st.session_state.input_guess
    if guess is None or guess < 1 or guess > 100:
        st.session_state.message = "⚠️ 1부터 100 사이의 숫자를 입력해 주세요."
        st.session_state.message_type = "warning"
        return

    st.session_state.attempts += 1
    secret = st.session_state.secret_number

    if guess < secret:
        st.session_state.message = f"📈 **UP!** {guess}보다 **큰** 숫자입니다."
        st.session_state.message_type = "up"
        st.session_state.history.insert(
            0, {"시도 횟수": f"{st.session_state.attempts}회", "입력한 숫자": guess, "판정": "UP 📈"}
        )
    elif guess > secret:
        st.session_state.message = f"📉 **DOWN!** {guess}보다 **작은** 숫자입니다."
        st.session_state.message_type = "down"
        st.session_state.history.insert(
            0,
            {
                "시도 횟수": f"{st.session_state.attempts}회",
                "입력한 숫자": guess,
                "판정": "DOWN 📉",
            },
        )
    else:
        st.session_state.game_over = True
        st.session_state.history.insert(
            0,
            {
                "시도 횟수": f"{st.session_state.attempts}회",
                "입력한 숫자": guess,
                "판정": "정답! 🎉",
            },
        )
        if (
            st.session_state.best_score is None
            or st.session_state.attempts < st.session_state.best_score
        ):
            st.session_state.best_score = st.session_state.attempts


# 4. 게임 성공 시 (게임 완료) 화면
if st.session_state.game_over:
    st.success(
        f"🎉 **정답입니다!** 총 **{st.session_state.attempts}번** 만에 숫자를 맞추셨습니다!"
    )
    if st.session_state.attempts == st.session_state.best_score:
        st.balloons()
        st.info(
            f"🥇 **축하합니다! 최고 기록 달성! ({st.session_state.best_score}회)**"
        )

    st.subheader("게임을 다시 하시겠습니까?")
    col_retry, col_exit = st.columns(2)
    with col_retry:
        if st.button("🔄 다시 시도하기", type="primary", use_container_width=True):
            init_game()
            st.rerun()
    with col_exit:
        if st.button("🚪 종료하기 (기록 초기화)", use_container_width=True):
            init_game(reset_best=True)
            st.rerun()

# 5. 진행 중 화면 (숫자 입력)
else:
    with st.form(key="guess_form", clear_on_submit=False):
        st.number_input(
            "1부터 100 사이의 숫자를 입력하세요:",
            min_value=1,
            max_value=100,
            step=1,
            value=50,
            key="input_guess",
        )
        submit_button = st.form_submit_button(
            "정답 확인 🎯", use_container_width=True, on_click=handle_guess
        )

    # 결과/힌트 메시지 출력
    if st.session_state.message:
        if st.session_state.message_type == "up":
            st.warning(st.session_state.message)
        elif st.session_state.message_type == "down":
            st.error(st.session_state.message)
        elif st.session_state.message_type == "warning":
            st.info(st.session_state.message)

    st.write("")
    if st.button("🔄 게임 중도 재시작", use_container_width=True):
        init_game()
        st.rerun()

# 6. 이전 시도 기록 테이블 표시
if st.session_state.history:
    st.markdown("---")
    st.subheader("📜 이번 판 시도 히스토리")
    st.dataframe(st.session_state.history, use_container_width=True)
