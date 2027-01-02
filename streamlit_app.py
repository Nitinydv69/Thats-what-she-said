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
    .twss-note { color:var(--twss-muted); font-size:12px; }\n    .twss-caption { color:#e7edf2; font-size:14px; line-height:1.55; margin:9px 2px 3px; font-weight:500; }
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




CLUES = [
    {"keys": ("stuck", "jammed", "slipping", "fit inside"), "caption": "A rubber duck is wedged in a drain. Getting it out might take some careful manoeuvring.", "draw": "duck"},
    {"keys": ("big", "bigger", "size"), "caption": "A tiny object is dwarfed by an absurdly oversized version beside it.", "draw": "big"},
    {"keys": ("fast", "early", "right now", "yet", "timing"), "caption": "The stopwatch is racing ahead. Someone is clearly in a hurry.", "draw": "clock"},
    {"keys": ("stop", "keep going", "pressure", "push", "hard"), "caption": "A hand is hovering over a giant button. One more push could set things off.", "draw": "button"},
    {"keys": ("wet", "water", "leak", "slippery"), "caption": "A glass has tipped over and water is spreading across the table. Grab a towel.", "draw": "water"},
    {"keys": ("long", "longer", "length"), "caption": "A yellow measuring tape keeps unrolling across the worktable. There is more of it than expected.", "draw": "tape"},
    {"keys": ("broke", "break", "bend", "wrong", "carefully"), "caption": "A pencil has snapped under pressure, leaving a little pile of splinters.", "draw": "pencil"},
    {"keys": ("smooth", "backwards", "tight", "twist", "key"), "caption": "Someone is trying to work a key into a lock. The angle matters.", "draw": "key"},
    {"keys": ("mess", "messy", "accident", "clean", "spill"), "caption": "A bucket of bright paint has tipped over. The floor is now part of the project.", "draw": "spill"},
    {"keys": ("work", "printer", "mechanical", "sound", "noise"), "caption": "The office printer has jammed again. A warning light flashes as paper gets stuck.", "draw": "printer"},
    {"keys": ("support", "help"), "caption": "A stack of books leans at a dangerous angle. A little support would save the day.", "draw": "books"},
    {"keys": ("rain", "umbrella", "drip"), "caption": "An umbrella is doing its best in a downpour. At least somebody came prepared.", "draw": "umbrella"},
    {"keys": ("tangle", "cable", "complicated"), "caption": "A pair of earbuds has tied itself into a knot that should be impossible.", "draw": "cables"},
    {"keys": ("shaking", "spin", "intense", "violent"), "caption": "The washing machine is shaking through its spin cycle. Something is unbalanced.", "draw": "washer"},
    {"keys": ("came out", "exploded", "suddenly", "perfectly"), "caption": "A fizzy drink erupts the moment the tab is opened. That happened quickly.", "draw": "soda"},
    {"keys": ("soft", "gentler", "plant", "care"), "caption": "A little plant is getting a careful watering. Easy does it — those leaves are delicate.", "draw": "plant"},
]

def find_clue(sentence):
    text = sentence.lower().replace("’", "'")
    matches = []
    for clue in CLUES:
        keys = [key for key in clue["keys"] if key in text]
        if keys:
            matches.append((max(map(len, keys)), clue))
    return max(matches, key=lambda x: x[0])[1] if matches else CLUES[0]

def clue_svg(clue):
    """Make a pictorial SVG scene; kept inline to avoid static-file URL problems."""
    art = {
      "duck": '<rect x="45" y="175" width="230" height="22" rx="11" fill="#647b8a"/><circle cx="158" cy="128" r="52" fill="#f3c84b"/><circle cx="143" cy="111" r="6"/><circle cx="174" cy="111" r="6"/><path d="M197 128l40 12-38 14z" fill="#ed7b37"/><path d="M95 185q40-25 80 0" fill="none" stroke="#8da7ff" stroke-width="8"/>',
      "big": '<circle cx="102" cy="150" r="35" fill="#8da7ff"/><circle cx="220" cy="135" r="82" fill="#b8f36b"/><path d="M65 220h190" stroke="#f2f4f0" stroke-width="8"/>',
      "clock": '<circle cx="160" cy="132" r="78" fill="#e7edf2" stroke="#8da7ff" stroke-width="12"/><path d="M160 132V72M160 132l45 25" stroke="#18232c" stroke-width="10" stroke-linecap="round"/><path d="M145 42h30M160 42V29" stroke="#b8f36b" stroke-width="10"/>',
      "button": '<rect x="55" y="143" width="210" height="55" rx="25" fill="#263643"/><circle cx="160" cy="125" r="66" fill="#b8f36b"/><path d="M160 34V18M80 66L65 50M240 66l15-16" stroke="#8da7ff" stroke-width="10"/>',
      "water": '<path d="M90 62h140l-12 118q-58 40-116 0z" fill="#8da7ff" fill-opacity=".4" stroke="#8da7ff" stroke-width="7"/><path d="M90 145q65 25 140 0" fill="none" stroke="#b8f36b" stroke-width="8"/><path d="M65 210q95-28 190 0" fill="none" stroke="#8da7ff" stroke-width="12"/>',
      "tape": '<path d="M48 75h205v34H48z" fill="#252f38" stroke="#b8f36b" stroke-width="5"/><path d="M80 75v20m28-20v12m28-12v20m28-20v12m28-12v20m28-20v12" stroke="#f3c84b" stroke-width="5"/><path d="M48 190q45-70 90 0t115 0" fill="none" stroke="#f3c84b" stroke-width="18" stroke-linecap="round"/><path d="M55 215h205" stroke="#8da7ff" stroke-width="7"/>',
      "pencil": '<path d="M70 190l120-120 40 40-120 120z" fill="#f3c84b"/><path d="M70 190l-17 42 42-17" fill="#e8c5a1"/><path d="M172 89l40 40" stroke="#18232c" stroke-width="8"/><path d="M215 55l18-18m10 55l22-3" stroke="#8da7ff" stroke-width="8"/>',
      "key": '<rect x="170" y="85" width="100" height="95" rx="16" fill="#243542"/><circle cx="105" cy="130" r="32" fill="none" stroke="#f3c84b" stroke-width="15"/><path d="M135 130h100v18h-28v20h-18v-20h-54" fill="#f3c84b"/>',
      "spill": '<path d="M90 70h140l-15 80H105z" fill="#8da7ff"/><path d="M105 150q-30 30 5 65h100q40-35 5-65z" fill="#b8f36b"/><path d="M60 220q100-25 200 0" stroke="#b8f36b" stroke-width="15" fill="none"/>',
      "printer": '<rect x="55" y="80" width="210" height="125" rx="15" fill="#8da7ff"/><rect x="90" y="50" width="140" height="58" rx="8" fill="#e8edf0"/><rect x="90" y="120" width="140" height="42" rx="6" fill="#18232c"/><path d="M100 178h120l-20 48H120z" fill="#f2f4f0"/><circle cx="238" cy="103" r="10" fill="#ff735f"/>',
      "books": '<path d="M65 75h175v45H65zM78 127h160v45H78zM90 180h145v42H90z" fill="#8da7ff"/><path d="M190 220l55-82 30 82z" fill="#b8f36b"/>',
      "umbrella": '<path d="M42 130q118-160 236 0z" fill="#8da7ff"/><path d="M160 130v85q0 20 18 2" stroke="#b8f36b" stroke-width="12" fill="none"/><path d="M72 40l-10 18m88-28v22m75-12l10 18" stroke="#8da7ff" stroke-width="7"/>',
      "cables": '<path d="M55 100q0-60 65-20t25 80q-45 55-75-5t80-70q70 0 25 80t-90 25" fill="none" stroke="#b8f36b" stroke-width="14" stroke-linecap="round"/><path d="M60 210h25m150-155h25" stroke="#8da7ff" stroke-width="14"/>',
      "washer": '<rect x="65" y="50" width="190" height="165" rx="18" fill="#8da7ff"/><circle cx="160" cy="135" r="58" fill="#18232c" stroke="#b8f36b" stroke-width="12"/><path d="M36 95l-16-12m260 12l16-12M36 175l-16 12m260-12l16 12" stroke="#b8f36b" stroke-width="8"/>',
      "soda": '<rect x="100" y="72" width="120" height="150" rx="24" fill="#b8f36b"/><ellipse cx="160" cy="76" rx="60" ry="15" fill="#dbe3e7"/><path d="M160 34l-12 25m-60 20l22 10m120-10l-22 10" stroke="#8da7ff" stroke-width="9"/>',
      "plant": '<path d="M160 200v-85m0 48q-83-8-70-83 70-6 70 83m0-16q73 0 73-75-67-5-73 75" fill="#79d8bc" stroke="#b8f36b" stroke-width="8"/><path d="M92 205h136" stroke="#8da7ff" stroke-width="13" stroke-linecap="round"/>'
    }
    drawing = art[clue["draw"]]
    return ('<svg viewBox="0 0 320 250" role="img" aria-label="Visual clue illustration" xmlns="http://www.w3.org/2000/svg">'
            '<defs><linearGradient id="cluebg" x2="1" y2="1"><stop stop-color="#1b2731"/><stop offset="1" stop-color="#10161d"/></linearGradient></defs>'
            '<rect width="320" height="250" rx="18" fill="url(#cluebg)"/>'
            '<circle cx="160" cy="125" r="108" fill="#18232c" stroke="#ffffff" stroke-opacity=".08"/>'
            + drawing + '</svg>')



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

clue = find_clue(question["sentence"])
st.markdown('<div class="twss-meta">VISUAL CLUE · LOOK CLOSER</div>', unsafe_allow_html=True)
st.image(clue_svg(clue), use_container_width=True)
st.markdown(f'<p class="twss-caption">{clue["caption"]}</p><p class="twss-note">A visual hint. Not the answer.</p>', unsafe_allow_html=True)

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
