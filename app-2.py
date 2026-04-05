import streamlit as st
import json
from datetime import datetime

# ================================================================
# PRIORITIZATION SKILL DEVELOPMENT AND TASK OVERLOAD SURVEY
# Fundamentals of Programming — 4BUIS008C
# ================================================================

# ── VARIABLE TYPES (all 10 required types) ──────────────────────
app_title: str          = "Prioritization & Task Overload Management Survey"  # str
version: float          = 1.0                                                  # float
total_questions: int    = 17                                                   # int
survey_active: bool     = False                                                # bool
score_range: range      = range(0, 69)                                         # range
state_labels: tuple     = (                                                    # tuple
    "Excellent Prioritization",
    "Good Overload Management",
    "Moderate Prioritization Skills",
    "Noticeable Task Overload",
    "High Overload",
    "Critical Overload"
)
allowed_name_chars: set = set(                                                 # set
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "-' "
)
allowed_formats: frozenset = frozenset(["json"])                               # frozenset
psych_states: dict = {                                                         # dict
    "Excellent Prioritization":       {"range": (0,  12), "color": "success",
        "message": "You demonstrate excellent prioritization skills. You manage tasks with confidence and efficiency.",
        "advice":  "Keep maintaining your strong habits — you are a great example for others!"},
    "Good Overload Management":       {"range": (13, 24), "color": "info",
        "message": "You generally manage your workload well with only minor lapses.",
        "advice":  "Consider using to-do lists and daily planning tools to stay consistent."},
    "Moderate Prioritization Skills": {"range": (25, 36), "color": "warning",
        "message": "You show moderate prioritization skills with some difficulty managing competing demands.",
        "advice":  "Try ranking your tasks each morning by urgency and importance."},
    "Noticeable Task Overload":       {"range": (37, 48), "color": "warning",
        "message": "You frequently struggle with workload and prioritization.",
        "advice":  "Structured time-management strategies such as the Eisenhower Matrix are recommended."},
    "High Overload":                  {"range": (49, 60), "color": "error",
        "message": "You are experiencing persistent difficulty prioritizing tasks.",
        "advice":  "Professional guidance or a time-management course is strongly advisable."},
    "Critical Overload":              {"range": (61, 68), "color": "error",
        "message": "Severe task overload is significantly affecting your wellbeing and academic performance.",
        "advice":  "Immediate support from a counsellor or academic advisor is strongly recommended."}
}
questions_list: list = []                                                      # list


# ================================================================
# FUNCTION 1 — Load questions from external JSON file
# ================================================================
def load_questions(filepath: str) -> list:
    """
    Reads survey questions from an external JSON file at runtime.
    Uses a while loop to retry loading up to 3 times if it fails.
    Returns a list of question dictionaries.
    """
    loaded: list = []
    attempts: int = 0
    # while loop — retries file loading on failure
    while attempts < 3:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            break
        except FileNotFoundError:
            attempts += 1
    return loaded


# ================================================================
# FUNCTION 2 — Validate name (letters, hyphens, apostrophes, spaces)
# ================================================================
def validate_name(name: str) -> bool:
    """
    Validates a name field using a for loop to check each character.
    Only letters, hyphens, apostrophes and spaces are allowed.
    Covers names like O'Connor, Smith-Jones, Mary Ann.
    """
    if not name.strip():
        return False
    # for loop — input validation character by character
    for char in name.strip():
        if char not in allowed_name_chars:
            return False
    return True


# ================================================================
# FUNCTION 3 — Validate student ID (digits only)
# ================================================================
def validate_student_id(sid: str) -> bool:
    """
    Validates student ID using a while loop.
    Only digits are accepted — no letters or symbols.
    """
    if len(sid.strip()) == 0:
        return False
    index: int = 0
    # while loop — input validation digit by digit
    while index < len(sid.strip()):
        if not sid.strip()[index].isdigit():
            return False
        index += 1
    return True


# ================================================================
# FUNCTION 4 — Validate date of birth
# ================================================================
def validate_dob(dob: str) -> bool:
    """
    Validates date of birth — accepts YYYY-MM-DD or YYYY/MM/DD.
    Uses a for loop to try each accepted format.
    Checks that year is logically correct.
    """
    accepted_formats: list = ["%Y-%m-%d", "%Y/%m/%d"]
    parsed = None
    # for loop — tries each accepted date format
    for fmt in accepted_formats:
        try:
            parsed = datetime.strptime(dob.strip(), fmt)
            break
        except ValueError:
            continue
    if parsed is None:
        return False
    # if/elif/else — check year is reasonable
    if parsed.year < 1900:
        return False
    elif parsed.year > datetime.now().year:
        return False
    else:
        return True


# ================================================================
# FUNCTION 5 — Interpret total score into psychological state
# ================================================================
def interpret_score(score: int) -> str:
    """
    Matches a total score to a psychological state label.
    Uses if/elif/else conditional logic.
    """
    if score <= 12:
        return "Excellent Prioritization"
    elif score <= 24:
        return "Good Overload Management"
    elif score <= 36:
        return "Moderate Prioritization Skills"
    elif score <= 48:
        return "Noticeable Task Overload"
    elif score <= 60:
        return "High Overload"
    else:
        return "Critical Overload"


# ================================================================
# FUNCTION 6 — Save results to JSON file
# ================================================================
def save_results(record: dict, filename: str) -> bool:
    """
    Saves a survey result dictionary to a JSON file.
    Returns True if successful, False if an error occurs.
    """
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2)
        return True
    except Exception:
        return False


# ================================================================
# LOAD QUESTIONS FROM EXTERNAL FILE AT RUNTIME
# ================================================================
questions_list = load_questions("questions.json")


# ================================================================
# STREAMLIT PAGE CONFIGURATION
# ================================================================
st.set_page_config(
    page_title=app_title,
    page_icon="📋",
    layout="centered"
)

# ── Header ──────────────────────────────────────────────────────
st.title("📋 " + app_title)
st.markdown(
    "This survey measures your prioritization skills and ability to manage "
    "academic task overload. Please answer all questions honestly."
)
st.caption(f"Version {version} | {total_questions} Questions | Max Score: {max(score_range)}")
st.markdown("---")

# ================================================================
# MODE SELECTION
# ================================================================
mode: str = st.radio(
    "**Please choose an option:**",
    ["📝 Start a new survey", "📂 Load existing results from file"]
)

st.markdown("---")

# ================================================================
# MODE 1 — LOAD EXISTING RESULTS
# ================================================================
if mode == "📂 Load existing results from file":
    st.subheader("📂 View Saved Results")
    st.info("Upload a previously saved JSON result file to view your results.")

    uploaded = st.file_uploader("Upload JSON result file", type=["json"])

    if uploaded is not None:
        try:
            data: dict = json.load(uploaded)
            st.success("✅ File loaded successfully!")

            st.markdown("### 👤 Participant Details")
            st.markdown(f"**Name:** {data.get('name', '')} {data.get('surname', '')}")
            st.markdown(f"**Date of Birth:** {data.get('dob', '')}")
            st.markdown(f"**Student ID:** {data.get('student_id', '')}")

            st.markdown("### 📊 Survey Results")
            score_val: int = data.get("total_score", 0)
            result_label: str = data.get("result", "")
            st.markdown(f"**Total Score:** {score_val} / {max(score_range)}")
            st.markdown(f"**Psychological State:** {result_label}")

            # if/elif/else — colour coded result
            if score_val <= 12:
                st.success(psych_states["Excellent Prioritization"]["message"])
            elif score_val <= 24:
                st.info(psych_states["Good Overload Management"]["message"])
            elif score_val <= 36:
                st.warning(psych_states["Moderate Prioritization Skills"]["message"])
            elif score_val <= 48:
                st.warning(psych_states["Noticeable Task Overload"]["message"])
            elif score_val <= 60:
                st.error(psych_states["High Overload"]["message"])
            else:
                st.error(psych_states["Critical Overload"]["message"])

            if st.checkbox("📋 Show detailed answer breakdown"):
                st.markdown("### Answer Breakdown")
                answers: list = data.get("answers", [])
                # for loop — display each answer
                for i in range(len(answers)):
                    st.write(f"**Q{i+1}:** {answers[i]['question']}")
                    st.write(f"→ {answers[i]['selected_option']} (Score: {answers[i]['score']})")
                    st.markdown("---")

        except Exception:
            st.error("❌ Could not read the file. Please upload a valid JSON result file.")

# ================================================================
# MODE 2 — NEW SURVEY
# ================================================================
else:
    st.subheader("📝 New Survey — Enter Your Details")

    # ── Input fields ─────────────────────────────────────────────
    name: str    = st.text_input("Given Name", placeholder="e.g. John")
    surname: str = st.text_input("Surname", placeholder="e.g. Smith-Jones")
    dob: str     = st.text_input("Date of Birth", placeholder="e.g. 2000-01-25 or 2000/01/25")
    sid: str     = st.text_input("Student ID (digits only)", placeholder="e.g. 123456")

    # ── Validate button ──────────────────────────────────────────
    if st.button("✅ Validate Details & Begin Survey"):
        errors: list = []

        if not validate_name(name):
            errors.append("❌ Given name is invalid. Only letters, hyphens, apostrophes and spaces allowed.")
        if not validate_name(surname):
            errors.append("❌ Surname is invalid. Only letters, hyphens, apostrophes and spaces allowed.")
        if not validate_dob(dob):
            errors.append("❌ Date of birth is invalid. Please use YYYY-MM-DD or YYYY/MM/DD format.")
        if not validate_student_id(sid):
            errors.append("❌ Student ID must contain digits only.")

        # if/elif/else — show errors or save state and proceed
        if len(errors) > 0:
            for error in errors:
                st.error(error)
        else:
            st.success("✅ All details validated! Please scroll down to answer the questions.")
            st.session_state["validated"]   = True
            st.session_state["name"]        = name
            st.session_state["surname"]     = surname
            st.session_state["dob"]         = dob
            st.session_state["sid"]         = sid

    # ── Survey questions (shown after validation) ─────────────────
    if st.session_state.get("validated"):
        st.markdown("---")
        st.subheader("📊 Survey Questions")
        st.info("Please answer all 17 questions honestly. Your responses are used to calculate your result.")

        if not questions_list:
            st.error("❌ Questions could not be loaded. Make sure questions.json is in the same folder as app.py.")
        else:
            total_score: int = 0
            answers: list    = []

            # Progress bar — shows how many questions have been interacted with
            answered_count: int = 0

            # for loop — iterates through all questions loaded from external file
            for idx in range(len(questions_list)):
                q        = questions_list[idx]
                labels   = [opt[0] for opt in q["opts"]]
                choice: str = st.selectbox(
                    f"**Q{idx + 1}.** {q['q']}",
                    labels,
                    key=f"q_{idx}"
                )

                # Find score for selected option
                q_score: int = 0
                for label, val in q["opts"]:
                    if label == choice:
                        q_score = val
                        break

                # Tick — shown when user selects any option other than the first
                if choice != labels[0]:
                    st.markdown("✅ Answered")
                    answered_count += 1

                total_score += q_score
                answers.append({
                    "question":        q["q"],
                    "selected_option": choice,
                    "score":           q_score
                })

            # Progress bar at bottom of questions
            st.markdown("---")
            st.markdown(f"**Progress: {answered_count} / {total_questions} questions answered**")
            st.progress(answered_count / total_questions)

            st.markdown("---")

            # ── Submit button ─────────────────────────────────────
            if st.button("📤 Submit & View My Results"):
                result: str = interpret_score(total_score)
                state_info: dict = psych_states[result]

                st.markdown("## 🎯 Your Result")
                st.markdown(f"**Total Score:** {total_score} / {max(score_range)}")
                st.markdown(f"**Psychological State:** {result}")

                # if/elif/else — display result with colour
                if total_score <= 12:
                    st.success(f"✅ {state_info['message']}")
                    st.success(f"💡 {state_info['advice']}")
                elif total_score <= 24:
                    st.info(f"🔵 {state_info['message']}")
                    st.info(f"💡 {state_info['advice']}")
                elif total_score <= 36:
                    st.warning(f"🟡 {state_info['message']}")
                    st.warning(f"💡 {state_info['advice']}")
                elif total_score <= 48:
                    st.warning(f"🟠 {state_info['message']}")
                    st.warning(f"💡 {state_info['advice']}")
                elif total_score <= 60:
                    st.error(f"🔴 {state_info['message']}")
                    st.error(f"💡 {state_info['advice']}")
                else:
                    st.error(f"🆘 {state_info['message']}")
                    st.error(f"💡 {state_info['advice']}")

                # ── Build result record ───────────────────────────
                record: dict = {
                    "name":        st.session_state["name"],
                    "surname":     st.session_state["surname"],
                    "dob":         st.session_state["dob"],
                    "student_id":  st.session_state["sid"],
                    "total_score": total_score,
                    "max_score":   max(score_range),
                    "result":      result,
                    "answers":     answers,
                    "timestamp":   datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "version":     version
                }

                # ── Save to JSON ──────────────────────────────────
                filename: str = f"{st.session_state['sid']}_result.json"
                saved: bool   = save_results(record, filename)

                if saved:
                    st.success(f"✅ Results saved as {filename}")

                # ── Download button ───────────────────────────────
                st.download_button(
                    label="⬇️ Download My Results (JSON)",
                    data=json.dumps(record, indent=2),
                    file_name=filename,
                    mime="application/json"
                )

                # Reset session after submission
                st.session_state["validated"] = False
