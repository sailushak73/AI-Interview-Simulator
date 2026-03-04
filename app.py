import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

st.set_page_config(page_title="InterviewIQ", layout="wide")

st.title("🧠 InterviewIQ – AI Technical Interview Evaluator")
st.caption("Practice Role-Based Technical Interviews and Get AI Feedback")

st.info("""
1️⃣ Select your role from the sidebar  
2️⃣ Click Start Interview  
3️⃣ Answer 15 technical questions  
4️⃣ Submit interview to receive AI evaluation  
""")

# ---------------- SESSION STATE ----------------

if "started" not in st.session_state:
    st.session_state.started = False

if "questions" not in st.session_state:
    st.session_state.questions = []

if "answers" not in st.session_state:
    st.session_state.answers = {}

if "current_q" not in st.session_state:
    st.session_state.current_q = 0

if "completed" not in st.session_state:
    st.session_state.completed = False

# ---------------- SIDEBAR ----------------

st.sidebar.title("Interview Settings")

api_key = st.sidebar.text_input("Enter Groq API Key", type="password")

role = st.sidebar.selectbox(
    "Select Role",
    [
        "Python Developer (Fresher)",
        "Java Developer (Fresher)",
        "AIML Developer (Intern)",
        "Data Analytics Intern",
        "Software Engineer (Entry-Level)",
        "Full Stack Developer (Junior)",
        "Backend Developer (Junior)"
    ]
)

start_btn = st.sidebar.button("🚀 Start Interview")

# ---------------- QUESTION GENERATION ----------------

def generate_questions(role, api_key):

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.4,
        groq_api_key=api_key
    )

    prompt = f"""
You are a senior software engineer conducting a technical interview.

Generate exactly 15 interview questions suitable for a {role}.

Candidate level: Freshers / Internship level.

Structure:

3 Easy Questions  
5 Medium Questions  
5 Moderate Questions  
2 Coding Logic Questions  

Rules:
- Avoid simple definitions like "What is programming?"
- Questions should test practical understanding
- Keep difficulty balanced for freshers
- Coding questions should ask approach, not full code

Return only numbered questions.
"""

    response = llm.invoke([HumanMessage(content=prompt)])

    questions = response.content.split("\n")

    clean_questions = [
        q.strip() for q in questions
        if q.strip() and q.strip()[0].isdigit()
    ]

    return clean_questions[:15]

# ---------------- EVALUATION ----------------

def evaluate_interview(role, qa_data, api_key):

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.2,
        groq_api_key=api_key
    )

    formatted_qa = ""

    for i, qa in enumerate(qa_data):
        formatted_qa += f"\nQuestion {i+1}: {qa['question']}\nAnswer: {qa['answer']}\n"

    prompt = f"""
You are a senior interviewer evaluating a completed technical interview.

Role: {role}

Below are the candidate's answers.

{formatted_qa}

Evaluate the candidate collectively.

Provide:

Technical Knowledge Score (0–10)  
Problem Solving Score (0–10)  
Coding Logic Score (0–10)  
Communication Clarity Score (0–10)  

Then provide:

Overall Recommendation  
(Hire / Borderline / Needs Improvement)

Strengths  
Weaknesses  
Areas to Improve  
Suggested Learning Plan
"""

    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        return response.content if response.content else "No feedback generated."
    except Exception as e:
        return f"Error generating feedback: {str(e)}"

# ---------------- START INTERVIEW ----------------

if start_btn:

    if not api_key:
        st.warning("Please enter Groq API Key.")
        st.stop()

    with st.spinner("Generating interview questions..."):

        questions = generate_questions(role, api_key)

        st.session_state.questions = questions
        st.session_state.started = True
        st.session_state.current_q = 0
        st.session_state.answers = {}
        st.session_state.completed = False

# ---------------- INTERVIEW FLOW ----------------

if st.session_state.started and not st.session_state.completed:

    q_index = st.session_state.current_q

    progress = q_index / 15
    st.progress(progress)

    if q_index < 15:

        st.subheader(f"Question {q_index+1} of 15")

        st.markdown(f"### {st.session_state.questions[q_index]}")

        answer = st.text_area(
            "Your Answer",
            value=st.session_state.answers.get(q_index, ""),
            key=f"answer_{q_index}",
            height=200
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("⬅ Previous Question"):

                if q_index > 0:
                    st.session_state.current_q -= 1
                    st.rerun()

        with col2:
            if st.button("Next Question"):

                if answer.strip() == "":
                    st.warning("Please answer before continuing.")
                else:
                    st.session_state.answers[q_index] = answer
                    st.session_state.current_q += 1
                    st.rerun()

    else:
        st.session_state.completed = True
        st.rerun()

# ---------------- FINAL SUBMISSION ----------------

if st.session_state.completed:

    st.success("Interview Completed!")

    st.write("Click below to receive your final evaluation.")

    if st.button("📊 Submit Interview & Get Final Feedback"):

        qa_data = []

        for i in range(15):
            qa_data.append({
                "question": st.session_state.questions[i],
                "answer": st.session_state.answers.get(i, "")
            })

        with st.spinner("Analyzing interview performance..."):

            feedback = evaluate_interview(role, qa_data, api_key)

        st.subheader("📈 Final Interview Evaluation")

        st.write(feedback)

        if st.button("🔄 Restart Interview"):

            st.session_state.started = False
            st.session_state.completed = False
            st.session_state.questions = []
            st.session_state.answers = {}
            st.session_state.current_q = 0

            st.rerun()