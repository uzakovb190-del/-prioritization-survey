import streamlit as st
import json
from datetime import datetime

# ================================================================
# VARIABLE TYPES — all 10 required types demonstrated clearly
# ================================================================
app_title: str         = "Prioritization & Task Overload Survey"   # str
version: float         = 1.0                                        # float
max_score: int         = 68                                         # int (17 questions x 4)
survey_active: bool    = False                                      # bool
score_range: range     = range(0, 69)                               # range
state_labels: tuple    = (                                          # tuple
    "Excellent Prioritization",
    "Good Overload Management",
    "Moderate Prioritization Skills",
    "Noticeable Task Overload",
    "High Overload",
    "Critical Overload"
)
allowed_chars: set     = set(                                       # set
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ-' "
)
frozen_formats: frozenset = frozenset(["json"])                     # frozenset
psych_states: dict     = {                                          # dict
    "Excellent Prioritization":       (0,  12),
    "Good Overload Management":       (13, 24),
    "Moderate Prioritization Skills": (25, 36),
    "Noticeable Task Overload":       (37, 48),
    "High Overload":                  (49, 60),
    "Critical Overload":              (61, 68)
}
questions_list: list   = []                                         # list (filled from file)

# ================================================================
# FUNCTION 1 — Load questions from external JSON file
# ================================================================
def load_questions(filepath: str) -> list:
    """
    Loads survey questions from an external JSON file.
    Uses a while loop to retry up to 3 times if the file fails to load.
    """
    loaded_questions: list = []
    attempts: int = 0

    # while loop — retries loading until successful or max attempts reached
    while attempts < 3:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                loaded_questions = json.load(f)
            break  # exit loop on success
        except FileNotFoundError:
            attempts += 1

    return loaded_questions


# ================================================================
# FUNCTION 2 — Validate student ID using a while loop
# ================================================================
def validate_student_id(sid: str) -> bool:
    """
    Validates that student ID contains only digits.
    Uses a while loop to check each character individually.
    """
    if len(sid) == 0:
        return False
    index: int = 0
    # while loop for input validation — checks digit by digit
    while index < len(sid):
        if not sid[index].isdigit():
            return False
        index += 1
    return True


# ================================================================
# FUNCTION 3 — Validate name fields
# ================================================================
def validate_name(name: str) -> bool:
    """
    Validates that a name contains only allowed characters.
    Uses a for loop to check each character.
    """
    if not name.strip():
        return False
    # for loop for input validation — checks each character
    for char in name.strip():
        if char not in allowed_chars:
            return False
    return True


# ================================================================
# FUNCTION 4 — Validate date of birth
# ================================================================
def validate_dob(dob: str) -> bool:
    """Validates date of birth in YYYY-MM-DD format."""
    try:
        datetime.strptime(dob, "%Y-%m-%d")
        return True
    except ValueError:
        return False


# ================================================================
# FUNCTION 5 — Interpret total score into psychological state
# ================================================================
def interpret_score(score: int) -> str:
    """Returns the psychological state label based on total score."""
    for state, (low, high) in psych_states.items():
        if low <= score <= high:
            return state
    return "Unknown"


# ================================================================
# FUNCTION 6 — Save results to JSON file
# ================================================================
def save_results(data: dict, filename: str) -> bool:
    """Saves survey results to a JSON file. Returns True if successful."""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception:
        return False


# ================================================================
# LOAD QUESTIONS FROM EXTERNAL FILE AT RUNTIME
# ================================================================
questions_list = load_questions("questions.json")


# ================================================================
# STREAMLIT APP — PAGE CONFIG
# ================================================================
st.set_page_config(page_title=app_title, page_icon="📋", layout="centered")
st.title(f"📋 {app_title}")
st.caption(f"Version {version} | Max Score: {max_score}")

# ================================================================
# MODE SELECTION — Load existing OR start new
# ================================================================
mode: str = st.radio(
    "Please choose an option to continue:",
    ["📝 Start a new survey", "📂 Load existing results"]
)

st.markdown("---")

# ================================================================
# MODE 1 — LOAD EXISTING RESULTS
# ================================================================
if mode == "📂 Load existing results":
    st.subheader("📂 Load Existing Results")
    st.info("Upload a previously saved JSON result file to view your results.")

    uploaded_file = st.file_uploader("Upload your result JSON file", type=["json"])

    if uploaded_file is not None:
        try:
            data: dict = json.load(uploaded_file)
            st.success("✅ Results loaded successfully!")
            st.markdown("### 👤 Participant Details")
            st.markdown(f"**Name:** {data.get('name', '')} {data.get('surname', '')}")
            st.markdown(f"**Student ID:** {data.get('student_id', '')}")
            st.markdown(f"**Date of Birth:** {data.get('dob', '')}")
            st.markdown("### 📊 Results")
            st.markdown(f"**Total Score:** {data.get('total_score', '')} / {max_score}")
            st.markdown(f"**Psychological State:** {data.get('result', '')}")

            # if/elif/else — display colour-coded result
            result_val: int = data.get("total_score", 0)
            if result_val <= 12:
                st.success("Excellent prioritization — you manage your tasks with confidence!")
            elif result_val <= 24:
                st.info("Good overload management — minor improvements may help.")
            elif result_val <= 36:
                st.warning("Moderate prioritization skills — consider daily planning practice.")
            elif result_val <= 48:
                st.warning("Noticeable task overload — structured strategies are recommended.")
            elif result_val <= 60:
                st.error("High overload — professional time-management guidance is advisable.")
            else:
                st.error("Critical overload — immediate support is strongly recommended.")

            if st.checkbox("Show detailed question answers"):
                st.markdown("### 📝 Answer Breakdown")
                answers: list = data.get("answers", [])
                for i, ans in enumerate(answers, 1):
                    st.write(f"**Q{i}:** {ans['question']}")
                    st.write(f"→ {ans['selected_option']} (Score: {ans['score']})")
                    st.markdown("---")

        except Exception:
            st.error("❌ Could not read the file. Please upload a valid JSON result file.")

# ================================================================
# MODE 2 — NEW SURVEY
# ================================================================
else:
    st.subheader("📝 New Survey")
    st.info("Please fill in your details below. All fields are required.")

    # User inputs
    name: str    = st.text_input("Given Name", placeholder="e.g. John")
    surname: str = st.text_input("Surname", placeholder="e.g. Smith")
    dob: str     = st.text_input("Date of Birth", placeholder="YYYY-MM-DD")
    sid: str     = st.text_input("Student ID (digits only)", placeholder="e.g. 123456")

    if st.button("✅ Validate & Start Survey"):
        errors: list = []

        # Validate all inputs using functions
        if not validate_name(name):
            errors.append("❌ Given name is invalid. Use letters, hyphens, apostrophes and spaces only.")
        if not validate_name(surname):
            errors.append("❌ Surname is invalid. Use letters, hyphens, apostrophes and spaces only.")
        if not validate_dob(dob):
            errors.append("❌ Date of birth is invalid. Please use YYYY-MM-DD format.")
        if not validate_student_id(sid):
            errors.append("❌ Student ID must contain digits only.")

        # if/elif/else — show errors or proceed
        if errors:
            for error in errors:
                st.error(error)
        else:
            st.success("✅ All details validated successfully!")
            st.session_state["survey_started"] = True
            st.session_state["name"]    = name
            st.session_state["surname"] = surname
            st.session_state["dob"]     = dob
            st.session_state["sid"]     = sid

    # ── Show questions after validation ──
    if st.session_state.get("survey_started"):
        st.markdown("---")
        st.subheader("📊 Please answer all questions honestly")

        if not questions_list:
            st.error("❌ Could not load questions. Please make sure questions.json is in the same folder.")
        else:
            total_score: int = 0
            answers: list    = []

            # for loop — iterates through all 17 questions from external file
            for idx in range(len(questions_list)):
                q = questions_list[idx]
                opt_labels: list = [opt[0] for opt in q["opts"]]
                choice: str = st.selectbox(
                    f"**Q{idx + 1}.** {q['q']}",
                    opt_labels,
                    key=f"question_{idx}"
                )

                # Find score for selected option
                score: int = 0
                for label, val in q["opts"]:
                    if label == choice:
                        score = val
                        break

                total_score += score
                answers.append({
                    "question":        q["q"],
                    "selected_option": choice,
                    "score":           score
                })

            st.markdown("---")

            if st.button("📤 Submit Survey"):
                result: str = interpret_score(total_score)

                # if/elif/else — colour-coded result display
                if total_score <= 12:
                    st.success(f"### ✅ {result}")
                    st.write("You demonstrate excellent prioritization skills. Keep it up!")
                elif total_score <= 24:
                    st.info(f"### 🔵 {result}")
                    st.write("You generally manage your workload well. Minor improvements can help.")
                elif total_score <= 36:
                    st.warning(f"### 🟡 {result}")
                    st.write("You show moderate prioritization skills. Daily ranking practice is advised.")
                elif total_score <= 48:
                    st.warning(f"### 🟠 {result}")
                    st.write("You are experiencing noticeable overload. Structured strategies recommended.")
                elif total_score <= 60:
                    st.error(f"### 🔴 {result}")
                    st.write("You are experiencing high overload. Professional guidance is advisable.")
                else:
                    st.error(f"### 🆘 {result}")
                    st.write("Critical overload detected. Immediate support is strongly recommended.")

                st.markdown(f"**Total Score:** {total_score} / {max_score}")

                # Build result record dictionary
                record: dict = {
                    "name":        st.session_state["name"],
                    "surname":     st.session_state["surname"],
                    "dob":         st.session_state["dob"],
                    "student_id":  st.session_state["sid"],
                    "total_score": total_score,
                    "result":      result,
                    "answers":     answers,
                    "version":     version
                }

                # Save results to JSON file
                filename: str = f"{st.session_state['sid']}_result.json"
                save_results(record, filename)

                # Download button
                st.download_button(
                    label="⬇️ Download Results as JSON",
                    data=json.dumps(record, indent=2),
                    file_name=filename,
                    mime="application/json"
                )

                # Reset session state
                st.session_state["survey_started"] = False
