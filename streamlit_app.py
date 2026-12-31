import random
import re
import streamlit as st

from data.questions import questions


# ---------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="TWSS Wordle — That's What She Said",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    :root {
      --twss-bg: #0b0d10;
      --twss-panel: #141920;
      --twss-line: rgba(255,255,255,.10);
      --twss-lime: #b8f36b;
      --twss-blue: #8da7ff;
      --twss-muted: #929ba5;
    }
    .stApp {
      background:
        radial-gradient(ellipse at 50% -15%, rgba(141,167,255,.13), transparent 42%),
        var(--twss-bg);
      color: #f2f4f0;
      font-family: 'Space Grotesk', sans-serif;
    }
    [data-testid="stHeader"] { background: transparent; }\n    [data-testid="stToolbar"] { display: none; }
    .block-container { max-width: 760px; padding-top: 2.3rem; padding-bottom: 4rem; }
    .twss-kicker {
      color: var(--twss-lime); font: 10px 'DM Mono', monospace;
      letter-spacing: .16em; text-transform: uppercase; margin-bottom: 12px;
    }
    .twss-title {
      font: 700 clamp(38px, 8vw, 66px)/.98 'Space Grotesk', sans-serif;
      letter-spacing: -.07em; color: #f2f4f0; margin: 0;
    }
    .twss-title span { color: var(--twss-lime); }
    .twss-subtitle { color: var(--twss-muted); margin: 13px 0 25px; font-size: 15px; }
    .twss-panel {
      background: linear-gradient(145deg, rgba(25,34,42,.96), rgba(15,20,26,.98));
      border: 1px solid var(--twss-line); border-radius: 18px;
      padding: 18px 20px; margin: 18px 0;
    }
    .twss-meta { color: var(--twss-muted); font: 10px 'DM Mono', monospace;
      letter-spacing: .08em; text-transform: uppercase; }
    .twss-meta strong { color: var(--twss-lime); font-weight: 500; }
    .twss-tile {
      min-height: 48px; display:flex; align-items:center; justify-content:center;
      padding: 9px 5px; border-radius: 8px; border: 1px solid rgba(255,255,255,.12);
      color: #fff; font: 600 12px 'DM Mono', monospace; text-transform: uppercase;
      overflow-wrap:anywhere; text-align:center; margin-bottom: 5px;
    }
    .twss-green { background:#538d4e; border-color:#538d4e; }
    .twss-yellow { background:#b59f3b; border-color:#b59f3b; }
    .twss-grey { background:#3a3f46; border-color:#3a3f46; }
    .twss-empty { background:#1b222a; border-color:rgba(255,255,255,.12); color:#aeb7c0; }
    .twss-note { color:var(--twss-muted); font-size:12px; }
    .twss-clue { background:linear-gradient(145deg,#17212a,#10151b); border:1px solid var(--twss-line); border-radius:18px; padding:14px; margin:18px 0 22px; }
    .twss-clue svg { display:block; width:100%; max-height:250px; margin:10px 0; border:1px solid rgba(255,255,255,.07); border-radius:12px; }
    .twss-art.art-0 {background-position:0% 0%}.twss-art.art-1 {background-position:33.333% 0%}.twss-art.art-2 {background-position:66.666% 0%}.twss-art.art-3 {background-position:100% 0%}
    .twss-art.art-4 {background-position:0% 33.333%}.twss-art.art-5 {background-position:33.333% 33.333%}.twss-art.art-6 {background-position:66.666% 33.333%}.twss-art.art-7 {background-position:100% 33.333%}
    .twss-art.art-8 {background-position:0% 66.666%}.twss-art.art-9 {background-position:33.333% 66.666%}.twss-art.art-10 {background-position:66.666% 66.666%}.twss-art.art-11 {background-position:100% 66.666%}
    .twss-art.art-12 {background-position:0% 100%}.twss-art.art-13 {background-position:33.333% 100%}.twss-art.art-14 {background-position:66.666% 100%}.twss-art.art-15 {background-position:100% 100%}
    [data-testid="stFormSubmitButton"] button, div.stButton > button[kind="primary"] {
      background:var(--twss-lime) !important; color:#0b0d10 !important; border:0 !important; font-weight:700;
    }
    div.stButton > button, div.stFormSubmitButton > button {
      border-radius:9px; min-height:42px;
    }
    [data-testid="stMetric"] {
      background:rgba(255,255,255,.035); border:1px solid var(--twss-line);
      border-radius:12px; padding:12px 15px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------
# Game rules and helpers
# ---------------------------------------------------------------------
MODE_RULES = {"Easy": {"guesses": 9, "hints": 3}, "Normal": {"guesses": 7, "hints": 2}, "Hard": {"guesses": 6, "hints": 1}}


def words_for_question(question):
    return re.findall(r"[A-Z0-9']+", question["sentence"].upper())


def available_questions(level):
    pool = [q for q in questions if q.get("difficulty", 1) <= level]
    return pool or questions


def choose_question(level, previous_sentence=None):
    pool = available_questions(level)
    fresh = [q for q in pool if q["sentence"] != previous_sentence]
    return random.choice(fresh or pool)


def score_for(guess_number, difficulty, hints_used):
    base = max(10, 100 - (guess_number - 1) * 10)
    return max(0, base + difficulty * 5 - hints_used * 10)


def evaluate_guess(guess_words, answer_words):
    """Wordle-style feedback with duplicate-word counts handled correctly."""
    result = ["grey"] * len(answer_words)
    remaining = answer_words.copy()

    for i, word in enumerate(guess_words):
        if word == answer_words[i]:
            result[i] = "green"
            remaining[i] = None

    for i, word in enumerate(guess_words):
        if result[i] == "green":
            continue
        if word in remaining:
            result[i] = "yellow"
            remaining[remaining.index(word)] = None

    return result


def start_round():
    previous = st.session_state.get("question", {}).get("sentence")
    question = choose_question(st.session_state.level, previous)
    st.session_state.question = question
    st.session_state.guesses = []
    st.session_state.hints_used = []
    st.session_state.round_over = False
    st.session_state.won = False
    st.session_state.message = ""


def hints_allowed(level):
    return MODE_RULES[st.session_state.get("mode", "Easy")]["hints"]




def clue_index(sentence):
    s = sentence.lower()
    rules = [(("longer", "length", "measuring tape", "tape measure"), 5), (("stuck", "slipping", "fit", "inside"), 0), (("big", "bigger", "size"), 1), (("fast", "early", "right now", "yet"), 2), (("stop", "keep going", "pressure", "push", "hard"), 3), (("wet", "water", "leak", "slippery"), 4), (("broke", "break", "wrong", "carefully"), 6), (("smooth", "backwards", "tight", "twist"), 7), (("mess", "messy", "accident", "fall"), 8), (("work", "printer", "mechanical", "sound", "noise"), 9), (("support", "help", "light"), 10), (("rain", "umbrella", "drip"), 11), (("tangle", "cable", "complicated"), 12), (("shaking", "spin", "intense", "violent"), 13), (("came out", "exploded", "spill", "perfectly"), 14), (("soft", "gentler", "plant", "care"), 15)]
    for words, index in rules:
        if any(word in s for word in words):
            return index
    return sum(map(ord, s)) % 16



def clue_caption(sentence):
    s = sentence.lower()
    captions = [
        (("stuck", "jammed", "slipping"), "Something has got itself wedged in a very inconvenient place."),
        (("big", "bigger", "size"), "The object is comically oversized — definitely not what the space was designed for."),
        (("fast", "early", "right now", "yet", "slow down", "longer than"), "A stopwatch is racing ahead; this one is all about timing."),
        (("pressure", "push", "hard", "stop", "keep going"), "Someone is putting a little too much force into that button."),
        (("wet", "water", "slippery", "leak", "soaked"), "A glass has tipped over and water is spreading everywhere."),
        (("long", "length"), "A measuring tape keeps unrolling, making the length impossible to ignore."),
        (("broke", "break", "bend"), "The pencil has snapped under pressure. Maybe go a little easier."),
        (("fit", "inside", "deeper", "pulled out"), "A key is being lined up with a keyhole — getting the fit just right."),
        (("mess", "messy", "clean", "spill"), "A bucket has tipped over and made a spectacular mess."),
        (("work", "printer", "sound", "noise", "mechanical"), "The office printer is jammed, flashing a warning and refusing to cooperate."),
        (("support", "help"), "A stack of books needs a support to stop it toppling over."),
        (("rain", "umbrella", "drip"), "An umbrella is trying its best while the rain comes down."),
        (("tangle", "complicated", "cable"), "A pair of earbuds has become a knot that nobody asked for."),
        (("shaking", "spin", "intense", "violent"), "The washing machine is shaking so much that something is clearly unbalanced."),
        (("sudden", "exploded", "came out", "everywhere"), "A fizzy drink has burst open and sprayed everywhere."),
        (("soft", "gentler", "carefully", "plant"), "A little plant is being watered gently — delicate handling matters.")
    ]
    for words, caption in captions:
        if any(word in s for word in words):
            return caption
    return "A small everyday mishap, illustrated with rather more drama than it deserves."


def clue_svg(index):
    """Self-contained original vector clue art; no external asset or URL."""
    art = [
        '<path d="M75 160 C35 80 125 55 145 125 S245 170 215 95" fill="none" stroke="#b8f36b" stroke-width="18" stroke-linecap="round"/><path d="M70 90 C35 25 145 15 150 85" fill="none" stroke="#8da7ff" stroke-width="12" stroke-linecap="round"/>',
        '<rect x="95" y="65" width="110" height="130" rx="18" fill="#8da7ff"/><path d="M110 65 V40 Q150 15 190 40 V65" fill="none" stroke="#b8f36b" stroke-width="12"/><path d="M110 130 H190" stroke="#18212b" stroke-width="8"/>',
        '<circle cx="150" cy="125" r="85" fill="#17232d" stroke="#b8f36b" stroke-width="12"/><path d="M150 125 L150 65 M150 125 L205 145" stroke="#f2f4f0" stroke-width="12" stroke-linecap="round"/><circle cx="150" cy="125" r="9" fill="#8da7ff"/>',
        '<path d="M55 175 Q150 30 245 175" fill="none" stroke="#b8f36b" stroke-width="22" stroke-linecap="round"/><path d="M75 190 H225" stroke="#8da7ff" stroke-width="12" stroke-linecap="round"/>',
        '<path d="M95 50 C60 100 80 145 120 150 C160 155 160 205 125 220 M190 55 C235 105 210 145 180 165" fill="none" stroke="#8da7ff" stroke-width="18" stroke-linecap="round"/><circle cx="150" cy="115" r="12" fill="#b8f36b"/>',
        '<path d="M55 175 H245 M75 145 V205 M225 145 V205 M150 65 V175" stroke="#b8f36b" stroke-width="12"/><path d="M130 85 L150 60 L170 85" fill="none" stroke="#8da7ff" stroke-width="10"/>',
        '<path d="M90 60 L210 190 M210 60 L90 190" stroke="#b8f36b" stroke-width="18" stroke-linecap="round"/><circle cx="150" cy="125" r="75" fill="none" stroke="#8da7ff" stroke-width="8"/>',
        '<rect x="75" y="45" width="150" height="175" rx="8" fill="#8da7ff"/><circle cx="195" cy="135" r="8" fill="#0b0d10"/><path d="M95 70 H175" stroke="#b8f36b" stroke-width="9"/>',
        '<path d="M80 60 Q150 25 220 60 L190 200 Q150 235 110 200 Z" fill="#b8f36b"/><path d="M95 80 Q150 120 205 80" fill="none" stroke="#8da7ff" stroke-width="12"/>',
        '<rect x="75" y="55" width="150" height="145" rx="12" fill="#8da7ff"/><rect x="95" y="80" width="110" height="70" rx="5" fill="#17232d"/><path d="M105 170 H195" stroke="#b8f36b" stroke-width="10"/>',
        '<path d="M150 45 V205 M80 90 H220" stroke="#b8f36b" stroke-width="12" stroke-linecap="round"/><circle cx="150" cy="125" r="65" fill="none" stroke="#8da7ff" stroke-width="14"/>',
        '<path d="M55 120 Q150 15 245 120 Z" fill="#8da7ff"/><path d="M150 120 V210 M95 210 H205" stroke="#b8f36b" stroke-width="12" stroke-linecap="round"/>',
        '<path d="M65 70 L235 190 M235 70 L65 190" stroke="#8da7ff" stroke-width="14" stroke-linecap="round"/><path d="M150 45 V215" stroke="#b8f36b" stroke-width="10"/>',
        '<circle cx="150" cy="125" r="80" fill="none" stroke="#8da7ff" stroke-width="16"/><path d="M150 45 V205 M70 125 H230" stroke="#b8f36b" stroke-width="10"/>',
        '<path d="M80 80 Q150 20 220 80 L200 195 Q150 230 100 195 Z" fill="#8da7ff"/><path d="M110 120 Q150 155 190 120" stroke="#b8f36b" stroke-width="12" fill="none"/>',
        '<path d="M150 210 V120 M150 155 C65 150 65 65 65 65 C140 55 150 100 150 120 M150 155 C235 150 235 65 235 65 C160 55 150 100 150 120" fill="#79d8bc" stroke="#b8f36b" stroke-width="8"/>'
    ]
    drawing = art[index % len(art)]
    return f'<svg viewBox="0 0 300 250" role="img" aria-label="Original visual clue illustration" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="cluebg" x2="1" y2="1"><stop stop-color="#1b2731"/><stop offset="1" stop-color="#10161d"/></linearGradient></defs><rect width="300" height="250" rx="18" fill="url(#cluebg)"/><circle cx="150" cy="125" r="105" fill="#18232c" stroke="#ffffff" stroke-opacity=".08"/>{drawing}</svg>'


def reset_game():
    st.session_state.level = 1
    st.session_state.solved_this_level = 0
    st.session_state.total_score = 0
    st.session_state.high_score = 0
    start_round()


if "question" not in st.session_state:
    st.session_state.mode = "Easy"
    st.session_state.level = 1
    st.session_state.solved_this_level = 0
    st.session_state.total_score = 0
    st.session_state.high_score = 0
    start_round()


# ---------------------------------------------------------------------
# Header and status
# ---------------------------------------------------------------------
st.markdown('<div class="twss-kicker">A WORD GAME WITH QUESTIONABLE SENTENCES</div>', unsafe_allow_html=True)
st.markdown('<h1 class="twss-title">THAT’S WHAT<br><span>SHE SAID.</span></h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="twss-subtitle">One suspicious sentence. A visual clue. How innocent can your guess possibly be?</p>',
    unsafe_allow_html=True,
)

question = st.session_state.question
answer = words_for_question(question)
MAX_GUESSES = MODE_RULES[st.session_state.get("mode", "Easy")]["guesses"]
guess_count = len(st.session_state.guesses)
hints_remaining = max(0, hints_allowed(st.session_state.level) - len(st.session_state.hints_used))

m1, m2, m3 = st.columns(3)
m1.metric("LEVEL", st.session_state.level)
m2.metric("TOTAL SCORE", st.session_state.total_score)
m3.metric("SOLVED THIS LEVEL", f'{st.session_state.solved_this_level}/10')

st.markdown(
    f'<div class="twss-panel"><div class="twss-meta">CATEGORY <strong>{question.get("category", "classic").replace("_", " ").upper()}</strong>'
    f' &nbsp;·&nbsp; DIFFICULTY <strong>{question.get("difficulty", 1)}/10</strong>'
    f' &nbsp;·&nbsp; GUESSES <strong>{guess_count}/{MAX_GUESSES}</strong></div>'
    f'<p style="margin:12px 0 0;color:#dce2e7">The sentence contains <strong>{len(answer)} words</strong>.'
    ' Guess every word in the correct order.</p></div>',
    unsafe_allow_html=True,
)

mode_col, mode_note = st.columns([1, 2])
with mode_col:
    selected_mode = st.selectbox("DIFFICULTY MODE", list(MODE_RULES), index=list(MODE_RULES).index(st.session_state.mode))
    if selected_mode != st.session_state.mode:
        st.session_state.mode = selected_mode
        st.session_state.guesses = []
        st.session_state.hints_used = []
        st.session_state.round_over = False
        st.session_state.message = ""
        st.rerun()
with mode_note:
    st.markdown(f'<p class="twss-note" style="padding-top:27px">{MODE_RULES[st.session_state.mode]["guesses"]} guesses · {MODE_RULES[st.session_state.mode]["hints"]} hints</p>', unsafe_allow_html=True)

idx = clue_index(question["sentence"])
st.markdown('<div class="twss-clue"><div class="twss-meta">VISUAL CLUE · LOOK CLOSER</div></div>', unsafe_allow_html=True)
if idx == 5:
    st.image(
        "https://images.pexels.com/photos/7147596/pexels-photo-7147596.jpeg?cs=srgb&dl=pexels-michael-burrows-7147596.jpg&fm=jpg",
        use_container_width=True,
        caption="A real measuring tape uncoils across a worktable — a visual cue for length."
    )
    st.markdown('<div class="twss-note">Photo: Michael Burrows / Pexels · Free to use under the Pexels licence.</div>', unsafe_allow_html=True)
else:
    st.markdown(clue_svg(idx), unsafe_allow_html=True)
st.markdown(f'<div class="twss-caption">{clue_caption(question["sentence"])}</div><div class="twss-note">A visual hint. Not the answer.</div></div>', unsafe_allow_html=True)

# Legend
legend = st.columns(3)
legend[0].markdown("🟩 **Right word, right place**")
legend[1].markdown("🟨 **Right word, wrong place**")
legend[2].markdown("⬛ **Not in the sentence**")


# ---------------------------------------------------------------------
# Guess history
# ---------------------------------------------------------------------
if not st.session_state.guesses:
    st.markdown('<p class="twss-note">Your guesses will appear here. Make the first one count.</p>', unsafe_allow_html=True)

for index, entry in enumerate(st.session_state.guesses, start=1):
    st.markdown(f'<div class="twss-meta" style="margin:15px 0 7px">GUESS {index}</div>', unsafe_allow_html=True)
    cols = st.columns(len(answer), gap="small")
    for col, word, state in zip(cols, entry["words"], entry["result"]):
        css = {"green": "twss-green", "yellow": "twss-yellow", "grey": "twss-grey"}[state]
        col.markdown(f'<div class="twss-tile {css}">{word}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------
# Active round
# ---------------------------------------------------------------------
if not st.session_state.round_over:
    remaining_guesses = MAX_GUESSES - guess_count
    with st.form("guess_form", clear_on_submit=True):
        guess_text = st.text_input(
            "YOUR GUESS",
            placeholder=f"Enter exactly {len(answer)} words...",
            disabled=remaining_guesses <= 0,
            label_visibility="visible",
        )
        submitted = st.form_submit_button(
            "Lock in guess",
            type="primary",
            disabled=remaining_guesses <= 0,
            use_container_width=True,
        )

    if submitted:
        guess_words = re.findall(r"[A-Z0-9']+", guess_text.upper())
        if len(guess_words) != len(answer):
            st.session_state.message = f"That sentence needs exactly {len(answer)} words. Your guess wasn't counted."
        else:
            result = evaluate_guess(guess_words, answer)
            st.session_state.guesses.append({"words": guess_words, "result": result})
            st.session_state.message = ""
            if guess_words == answer:
                st.session_state.round_over = True
                st.session_state.won = True
                gained = score_for(len(st.session_state.guesses), question.get("difficulty", 1), len(st.session_state.hints_used))
                st.session_state.total_score += gained
                st.session_state.high_score = max(st.session_state.high_score, st.session_state.total_score)
                st.session_state.last_score = gained
                st.session_state.solved_this_level += 1
                if st.session_state.solved_this_level >= 10:
                    st.session_state.level += 1
                    st.session_state.solved_this_level = 0
                    st.session_state.level_up = True
                else:
                    st.session_state.level_up = False
            elif len(st.session_state.guesses) >= MAX_GUESSES:
                st.session_state.round_over = True
                st.session_state.won = False
                st.session_state.high_score = max(st.session_state.high_score, st.session_state.total_score)
        st.rerun()

    if st.session_state.message:
        st.warning(st.session_state.message)

    hint_col, hint_info = st.columns([1, 2])
    with hint_col:
        if st.button("💡 Get a hint", disabled=(hints_remaining <= 0 or guess_count >= MAX_GUESSES), use_container_width=True):
            guessed = {word for entry in st.session_state.guesses for word in entry["words"]}
            candidates = [
                word for word in answer
                if word not in st.session_state.hints_used and word not in guessed
            ]
            if candidates:
                hint = random.choice(candidates)
                st.session_state.hints_used.append(hint)
                hint_number = len(st.session_state.hints_used)
                position = answer.index(hint) + 1
                if hint_number == 1:
                    st.session_state.latest_hint = f"Word {position} starts with “{hint[0]}” and has {len(hint)} letters."
                elif hint_number == 2:
                    st.session_state.latest_hint = f"Word {position} starts with “{hint[0]}”."
                else:
                    st.session_state.latest_hint = f"Word {position} is “{hint}”."
            else:
                st.session_state.latest_hint = "No unrevealed words left."
            st.rerun()
    with hint_info:
        st.markdown(f'<p class="twss-note" style="padding-top:10px">Hints remaining: {hints_remaining}. Each hint costs 10 points.</p>', unsafe_allow_html=True)

    if st.session_state.get("latest_hint"):
        st.info(f"Hint: **{st.session_state.latest_hint}**")


# ---------------------------------------------------------------------
# Round result and progression
# ---------------------------------------------------------------------
if st.session_state.round_over:
    if st.session_state.won:
        st.success(f"THAT'S WHAT SHE SAID! You got it in {len(st.session_state.guesses)} guesses. +{st.session_state.last_score} points.")
        if st.session_state.get("level_up"):
            st.balloons()
            st.info(f"Level up! You're now on level {st.session_state.level}.")
    else:
        st.error("Out of guesses. She never said that…")
        st.markdown(f"**The sentence was:** {question['sentence'].upper()}")

    if st.button("Next sentence →", type="primary", use_container_width=True):
        st.session_state.pop("latest_hint", None)
        st.session_state.pop("level_up", None)
        start_round()
        st.rerun()

st.divider()
footer_left, footer_right = st.columns([2, 1])
with footer_left:
    st.caption("TWSS WORDLE · BUILT FOR THE INAPPROPRIATELY MINDED")
with footer_right:
    if st.button("↻ Restart game", use_container_width=True):
        reset_game()
        st.rerun()
