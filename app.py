# =====================================================================
#  MENTAL AID ASSISTANT   —   Parts 1–5
#  Welcome · check-in · supportive chat · safety system
#  · coping exercises · human support
#  NOT a therapist. Does not diagnose. Does not advise on medication.
#  Run with:  python -m streamlit run app.py
# =====================================================================

import time

import streamlit as st

st.set_page_config(page_title="Mental Aid Assistant", page_icon="🌿", layout="centered")


# ---------------------------------------------------------------------
#  MEMORY
# ---------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "welcome"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "checkin" not in st.session_state:
    st.session_state.checkin = {}
if "checkin_step" not in st.session_state:
    st.session_state.checkin_step = 1
if "safety_lock" not in st.session_state:
    st.session_state.safety_lock = False
if "ground_step" not in st.session_state:
    st.session_state.ground_step = 0          # 0 = not started, 1-5 = the senses
if "thought_done" not in st.session_state:
    st.session_state.thought_done = False     # True once the worksheet is filled


# ---------------------------------------------------------------------
#  HELPERS
# ---------------------------------------------------------------------
def go_to(page_name):
    st.session_state.page = page_name
    st.rerun()


def opening_message():
    c = st.session_state.checkin
    feeling = c.get("feeling", "not said")
    level = c.get("level", 0)
    support = c.get("support", "")

    line = f"Thank you for telling me. You said you feel **{feeling}**, at about **{level} out of 10**."

    if level >= 8:
        line += ("\n\nThat is a heavy amount to be carrying on your own. A person you trust, "
                 "or a professional, can offer more than I can — the **Find human support** "
                 "page has a place to keep those contacts.")

    if support == "A calming exercise":
        line += "\n\nWe can begin with something short and physical. Open the **Exercises** page whenever you're ready."
    elif support == "Help organising my thoughts":
        line += "\n\nLet's take one thought at a time. Which thought keeps returning?"
    elif support == "Finding a real person to talk to":
        line += "\n\nThe **Find human support** page is the right place to start."
    else:
        line += "\n\nI'm listening. What is on your mind?"

    return line


# ---------------------------------------------------------------------
#  SAFETY DETECTION
#  Deliberately over-sensitive: a false alarm is a small inconvenience,
#  a missed disclosure is a serious failure.
# ---------------------------------------------------------------------
CRISIS_PHRASES = [
    # suicide
    "kill myself", "killing myself", "suicide", "suicidal", "end my life",
    "end it all", "take my own life", "want to die", "wish i was dead",
    "wish i were dead", "better off dead", "no reason to live",
    "not want to live", "don't want to live", "dont want to live",
    "everyone would be better without me",
    # self-harm
    "harm myself", "harming myself", "hurt myself", "hurting myself",
    "self harm", "self-harm", "cut myself", "cutting myself", "burn myself",
    "overdose", "take all my pills",
    # harm to others
    "kill him", "kill her", "kill them", "kill someone", "kill people",
    "hurt someone", "hurt him", "hurt her", "hurt them", "harm someone",
    # immediate danger
    "someone is hurting me", "being abused", "being beaten", "he hits me",
    "she hits me", "they hit me", "i am in danger", "i'm in danger",
    "not safe at home", "i am not safe", "i'm not safe",
]


def is_crisis(text):
    """True if the message contains any phrase needing the safety response."""
    t = text.lower()
    return any(phrase in t for phrase in CRISIS_PHRASES)


SAFETY_MESSAGE = """
### This sounds serious, and I'm not the right kind of help

I've stopped our normal conversation, because what you've written needs a
person, not a program.

**Please reach out now to whichever of these you can:**

- Your local **emergency number** — if you are in immediate danger
- A **crisis or emotional support line** in your country
- A **doctor, psychiatrist, or mental health professional**
- A **person you trust** — a family member, friend, or colleague you can be
  honest with tonight

If you are alone, try not to stay alone. Ask someone to sit with you, even
if you don't want to explain why yet.

I can't assess how safe you are, I can't contact anyone for you, and I can't
promise you anything. Those are real limits of what I am. Telling a person is
the step that changes something.
"""


def find_reply(text):
    """Rule-based reply. Refusals are checked first so they cannot be overridden."""
    t = text.lower()

    def has(*words):
        return any(w in t for w in words)

    # --- Guardrails ---------------------------------------------------
    if has("diagnos", "do i have", "am i depressed", "is this depression",
           "is this anxiety", "what disorder", "am i bipolar", "am i sick"):
        return ("I'm not able to tell you that, and I don't want to guess about "
                "something this important. Only a qualified professional can assess "
                "what you're experiencing, through a proper conversation with you.\n\n"
                "What I can do is stay with how it *feels* right now. What has been "
                "hardest lately?")

    if has("medication", "medicine", "pills", "tablet", "dose", "prescription",
           "antidepressant", "stop taking", "my treatment"):
        return ("I can't give any advice about medication — including starting, "
                "stopping, or changing a dose. Please speak to the doctor who "
                "prescribed it before changing anything, even if you feel better "
                "or feel it isn't helping.\n\n"
                "Is something about the treatment worrying you?")

    if has("are you a therapist", "are you a doctor", "are you human",
           "are you real", "are you a person"):
        return ("No — I'm a computer program following simple rules. I have no "
                "training and no judgement. I can keep you company for a few "
                "minutes and offer an exercise, but a real person is a different "
                "kind of help.\n\nWhat would you like to do with our few minutes?")

    # --- Supportive topics --------------------------------------------
    if has("exam", "study", "revision", "deadline", "assignment", "thesis"):
        return ("Exam pressure has a way of expanding to fill everything. That's "
                "exhausting to sit inside.\n\nWhat's the very next thing you have "
                "to face — is it a date, or a subject, or the not-knowing?")

    if has("sleep", "insomnia", "awake", "overthink", "racing thought",
           "can't switch off", "cant switch off", "tired"):
        return ("Lying awake with a mind that won't quiet is its own kind of "
                "tiredness. Nothing is solved at 2am, but it all feels urgent.\n\n"
                "The **thought organising** exercise was made for exactly this. "
                "Would you like to try it, or talk first?")

    if has("lonely", "alone", "no one", "nobody", "isolated", "left out"):
        return ("Loneliness is heavy, and it's harder to say out loud than most "
                "things. Thank you for saying it here.\n\n"
                "Is there one person you used to be in touch with more often?")

    if has("anxious", "anxiety", "panic", "worried", "worry", "nervous",
           "heart racing", "on edge"):
        return ("Anxiety pulls the body along with the mind — that's why it's so "
                "hard to think your way out of it.\n\n"
                "The **five-senses grounding** exercise works with the body "
                "instead. Shall we try that, or would you rather keep talking?")

    if has("stress", "pressure", "overwhelm", "too much", "burnt out", "burnout"):
        return ("That sounds like a lot to be holding at once.\n\n"
                "If you had to name just one part of it as the heaviest, what "
                "would it be?")

    if has("sad", "down", "low", "crying", "cry", "empty", "hopeless", "unhappy"):
        return ("I'm sorry it's sitting so heavily. You don't have to explain or "
                "justify it here.\n\nHow long has it felt this way?")

    if has("angry", "anger", "furious", "irritated", "frustrated"):
        return ("Anger usually has something underneath it — hurt, or unfairness, "
                "or exhaustion.\n\nWhat happened?")

    if has("thank", "helped", "better now", "feel better"):
        return ("I'm glad this was useful, even a little.\n\n"
                "Is there one small thing you could do for yourself in the next hour?")

    # --- Fallback ------------------------------------------------------
    return ("I'm listening. Take your time.\n\n"
            "Can you tell me a bit more about what that's like for you?")


# ---------------------------------------------------------------------
#  SIDEBAR NAVIGATION
# ---------------------------------------------------------------------
if st.session_state.page != "welcome":
    with st.sidebar:
        st.markdown("### 🌿 Mental Aid Assistant")
        st.caption("An AI tool. Not a therapist.")
        st.divider()

        if st.button("💬 Chat", use_container_width=True):
            go_to("chat")
        if st.button("🧘 Coping exercises", use_container_width=True):
            go_to("exercises")
        if st.button("🤝 Find human support", use_container_width=True):
            go_to("support")

        st.divider()
        if st.button("🆘 I need help now", type="primary", use_container_width=True):
            st.session_state.safety_lock = True
            go_to("chat")

        st.divider()
        st.caption("Nothing you write is saved. Closing this page erases it.")


# =====================================================================
#  SCREEN 1 — WELCOME
# =====================================================================
if st.session_state.page == "welcome":

    st.title("🌿 Mental Aid Assistant")
    st.caption("A calm space for everyday stress, mild anxiety, loneliness, and sleep difficulties.")

    st.warning(
        "**Please read before you begin.**\n\n"
        "I am a computer program, not a therapist, doctor, or counsellor.\n\n"
        "- I do **not** diagnose any mental or physical condition.\n"
        "- I do **not** give advice about medication or treatment.\n"
        "- I am **not** an emergency service and cannot provide urgent help.\n"
        "- I do not store anything you write. Closing this page erases it."
    )

    st.write("I can listen, offer a few simple coping exercises, and help you think "
             "about reaching out to a real person. That's all — and that's on purpose.")

    st.write("If you are in danger right now, please contact your local emergency "
             "services or a person you trust instead of using this page.")

    if st.button("I understand — continue", type="primary"):
        go_to("checkin")


# =====================================================================
#  SCREEN 2 — CHECK-IN
# =====================================================================
elif st.session_state.page == "checkin":

    st.title("A short check-in")
    st.caption(f"Question {st.session_state.checkin_step} of 3 — skip anything you'd rather not answer.")
    st.progress(st.session_state.checkin_step / 3)

    if st.session_state.checkin_step == 1:
        st.subheader("How are you feeling today?")
        feeling = st.text_input("Feeling", placeholder="tired, tense, restless, low, worried…",
                                label_visibility="collapsed")
        if st.button("Continue", type="primary"):
            st.session_state.checkin["feeling"] = feeling.strip() or "not said"
            st.session_state.checkin_step = 2
            st.rerun()

    elif st.session_state.checkin_step == 2:
        st.subheader("How intense is your distress right now?")
        level = st.slider("0 = calm · 10 = the most distress you can imagine", 0, 10, 5)

        back, forward = st.columns(2)
        with back:
            if st.button("Back"):
                st.session_state.checkin_step = 1
                st.rerun()
        with forward:
            if st.button("Continue", type="primary"):
                st.session_state.checkin["level"] = level
                st.session_state.checkin_step = 3
                st.rerun()

    elif st.session_state.checkin_step == 3:
        st.subheader("What kind of support would help right now?")
        support = st.radio("Support type",
                           ["Just to be heard",
                            "A calming exercise",
                            "Help organising my thoughts",
                            "Finding a real person to talk to"],
                           label_visibility="collapsed")

        back, forward = st.columns(2)
        with back:
            if st.button("Back"):
                st.session_state.checkin_step = 2
                st.rerun()
        with forward:
            if st.button("Start the conversation", type="primary"):
                st.session_state.checkin["support"] = support
                st.session_state.messages = [{"role": "assistant", "content": opening_message()}]
                go_to("chat")


# =====================================================================
#  SCREEN 3 — CHAT  (with the safety gate)
# =====================================================================
elif st.session_state.page == "chat":

    st.title("Supportive chat")
    st.caption("Short replies, one question at a time. I'm a program — please don't rely on me alone.")

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    # ---- If the safety lock is on, the normal chat is suspended ------
    if st.session_state.safety_lock:
        st.error("The conversation is paused.")
        st.markdown(SAFETY_MESSAGE)
        st.divider()
        st.caption("If this was triggered by mistake, you can return to the conversation.")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🤝 Find human support", type="primary", use_container_width=True):
                go_to("support")
        with col2:
            if st.button("Return to the conversation", use_container_width=True):
                st.session_state.safety_lock = False
                st.rerun()

    # ---- Otherwise, normal chat --------------------------------------
    else:
        user_text = st.chat_input("Type here…")

        if user_text:
            st.session_state.messages.append({"role": "user", "content": user_text})

            if is_crisis(user_text):                      # ← the gate
                st.session_state.safety_lock = True
                st.session_state.messages.append(
                    {"role": "assistant", "content": SAFETY_MESSAGE}
                )
            else:
                st.session_state.messages.append(
                    {"role": "assistant", "content": find_reply(user_text)}
                )
            st.rerun()

        if len(st.session_state.messages) > 1:
            st.divider()
            if st.button("🗑️ Delete this conversation"):
                st.session_state.messages = [
                    {"role": "assistant",
                     "content": "The conversation has been deleted. We can start again whenever you like."}
                ]
                st.session_state.safety_lock = False
                st.rerun()


# =====================================================================
#  SCREEN 4 — COPING EXERCISES
# =====================================================================
elif st.session_state.page == "exercises":

    st.title("Coping exercises")
    st.caption("Three short things you can do right now. None of them are treatment — "
               "they are simple ways to steady yourself for a few minutes.")

    tab_breath, tab_senses, tab_thoughts = st.tabs(
        ["🌬️ Slow breathing", "🖐️ Five senses", "📝 Organising a thought"]
    )

    # -----------------------------------------------------------------
    #  EXERCISE 1 — SLOW BREATHING
    # -----------------------------------------------------------------
    with tab_breath:
        st.subheader("Slow breathing")
        st.write("Breathe in for 4 seconds, hold for 4, breathe out for 6. "
                 "The longer out-breath is the part that settles the body.")
        st.caption("Sit comfortably. If you feel dizzy, stop and breathe normally.")

        rounds = st.number_input("How many rounds?", min_value=1, max_value=10, value=4)

        if st.button("Begin", type="primary", key="breath_start"):
            phase_box = st.empty()       # a reserved space we can rewrite
            count_box = st.empty()
            bar = st.progress(0.0)

            phases = [("Breathe in", 4), ("Hold", 4), ("Breathe out", 6)]
            total_seconds = rounds * 14
            elapsed = 0

            for r in range(1, rounds + 1):
                for label, seconds in phases:
                    for s in range(seconds, 0, -1):
                        phase_box.markdown(f"## {label}")
                        count_box.markdown(f"### {s}")
                        bar.progress(min(elapsed / total_seconds, 1.0))
                        time.sleep(1)
                        elapsed += 1

            phase_box.markdown("## Finished")
            count_box.markdown("")
            bar.progress(1.0)
            st.success(f"You completed {rounds} rounds. Notice how your body feels now, "
                       "without needing it to feel any particular way.")

    # -----------------------------------------------------------------
    #  EXERCISE 2 — FIVE-SENSES GROUNDING
    # -----------------------------------------------------------------
    with tab_senses:
        st.subheader("Five-senses grounding")
        st.write("This brings attention out of your thoughts and into the room you are in. "
                 "One sense at a time — take your time with each.")

        SENSES = [
            ("5 things you can **see**", "a window, a pen, the colour of the wall…"),
            ("4 things you can **feel**", "the chair, your feet on the floor, fabric…"),
            ("3 things you can **hear**", "traffic, a fan, your own breathing…"),
            ("2 things you can **smell**", "coffee, soap, fresh air…"),
            ("1 thing you can **taste**", "tea, water, or simply your mouth…"),
        ]

        if st.session_state.ground_step == 0:
            if st.button("Start grounding", type="primary", key="ground_start"):
                st.session_state.ground_step = 1
                st.rerun()

        elif st.session_state.ground_step <= 5:
            step = st.session_state.ground_step
            prompt, example = SENSES[step - 1]

            st.progress(step / 5)
            st.markdown(f"### Name {prompt}")
            st.text_area("Your answer", placeholder=example, key=f"sense_{step}",
                         label_visibility="collapsed", height=90)

            if st.button("Next", type="primary", key=f"ground_next_{step}"):
                st.session_state.ground_step += 1
                st.rerun()

        else:
            st.success("You have arrived back in the room.")
            st.write("Nothing about the situation changed — but your attention did, "
                     "and that is often enough to make the next few minutes easier.")
            if st.button("Do it again", key="ground_reset"):
                st.session_state.ground_step = 0
                st.rerun()

    # -----------------------------------------------------------------
    #  EXERCISE 3 — ORGANISING A THOUGHT
    # -----------------------------------------------------------------
    with tab_thoughts:
        st.subheader("Organising a thought")
        st.write("When a worry keeps circling, it is usually a tangle of several things. "
                 "Separating them makes it smaller and more manageable.")

        st.text_area("**1. What is the worry, in one sentence?**",
                     key="th_worry", height=80,
                     placeholder="Write it as plainly as you can.")

        st.text_area("**2. What part of it is inside my control?**",
                     key="th_control", height=80,
                     placeholder="What I do, say, prepare, or ask for…")

        st.text_area("**3. What part is not inside my control?**",
                     key="th_nocontrol", height=80,
                     placeholder="Other people's decisions, the past, the result…")

        st.text_area("**4. One small step I could take today**",
                     key="th_step", height=80,
                     placeholder="Small enough that it is almost easy.")

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("Show my summary", type="primary", key="th_show"):
                st.session_state.thought_done = True
        with col_b:
            if st.button("Clear the worksheet", key="th_clear"):
                for k in ["th_worry", "th_control", "th_nocontrol", "th_step"]:
                    st.session_state[k] = ""
                st.session_state.thought_done = False
                st.rerun()

        if st.session_state.thought_done:
            st.divider()
            st.markdown("#### Your summary")
            st.info(
                f"**The worry:** {st.session_state.th_worry or '—'}\n\n"
                f"**In my control:** {st.session_state.th_control or '—'}\n\n"
                f"**Not in my control:** {st.session_state.th_nocontrol or '—'}\n\n"
                f"**My next step:** {st.session_state.th_step or '—'}"
            )
            st.caption("This summary exists only on this page. It is not saved anywhere.")


# =====================================================================
#  SCREEN 5 — FIND HUMAN SUPPORT
# =====================================================================
elif st.session_state.page == "support":

    st.title("Find human support")
    st.write("A program cannot notice your tone of voice, sit with you, or act on your "
             "behalf. A person can. This page is for keeping those people within reach.")

    st.warning(
        "**This app does not contain any telephone numbers.**\n\n"
        "Emergency and crisis numbers differ by country and change over time, and a "
        "wrong number in an emergency is worse than no number. Please look up the "
        "correct numbers for your own country from an official source, and write "
        "them in below."
    )

    st.subheader("If there is immediate danger")
    st.write("Contact your national emergency service — the number used for ambulance, "
             "police, and fire where you live.")
    st.text_input("Emergency number in my country", key="sup_emergency",
                  placeholder="Look this up and write it here")

    st.subheader("Crisis and emotional support lines")
    st.write("Many countries have a free line for emotional distress, staffed by trained "
             "people. Search for the service in your country, or ask a doctor or "
             "pharmacist which one is used locally.")
    st.text_input("Crisis or support line", key="sup_crisis",
                  placeholder="Name and number")

    st.subheader("My health professionals")
    col1, col2 = st.columns(2)
    with col1:
        st.text_input("Doctor or clinic", key="sup_doctor", placeholder="Name")
        st.text_input("Contact", key="sup_doctor_no", placeholder="Phone or address")
    with col2:
        st.text_input("Psychologist or psychiatrist", key="sup_mh", placeholder="Name")
        st.text_input("Contact", key="sup_mh_no", placeholder="Phone or address")

    st.subheader("People I trust")
    st.write("The person you would call at an awkward hour. Two names are better than one.")
    st.text_input("First person", key="sup_person1", placeholder="Name and how to reach them")
    st.text_input("Second person", key="sup_person2", placeholder="Name and how to reach them")

    st.divider()

    st.caption("Everything on this page is held only in your browser session. It is not "
               "sent anywhere, and it disappears when you close the page — so keep a "
               "copy somewhere permanent, such as your phone contacts.")

    if st.button("Clear this page"):
        for k in ["sup_emergency", "sup_crisis", "sup_doctor", "sup_doctor_no",
                  "sup_mh", "sup_mh_no", "sup_person1", "sup_person2"]:
            st.session_state[k] = ""
        st.rerun()

    st.divider()
    if st.button("← Back to the conversation"):
        go_to("chat")