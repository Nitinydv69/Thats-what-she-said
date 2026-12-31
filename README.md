# TWSS Wordle

A cheeky, terminal-born Wordle-style word guessing game, now with a browser-playable Streamlit interface.

## Play locally

Python 3.10+ is recommended.

```bash
git clone https://github.com/Nitinydv69/Thats-what-she-said.git
cd Thats-what-she-said
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

On Windows, activate the environment with `.venv\\Scripts\\activate`.

## How to play

- Each round gives you a sentence category, difficulty and word count.
- Enter a guess with exactly the same number of words.
- Choose Easy (9 guesses, 3 hints), Normal (7 guesses, 2 hints) or Hard (6 guesses, 1 hint).
- Each round includes an original illustrated visual clue matched to the sentence.
- 🟩 means the word is correct and in the right position.
- 🟨 means the word is in the sentence but in another position.
- ⬛ means the word is not in the sentence.
- Hints become progressively more useful: word position, first letter, then a revealed word. Each hint reduces the round score.
- Solve ten sentences at a level to advance.

Scoring rewards solving in fewer guesses, adds a difficulty bonus and subtracts points for hints.

## Project structure

```text
.
├── data/
│   ├── questions.py
│   └── high_score.json
├── game_engine.py
├── wordle.py
├── streamlit_app.py
├── static/\n│   └── twss-clues.svg\n└── requirements.txt
```

- `wordle.py` is the original terminal game.
- `game_engine.py` contains the original terminal-game logic.
- `streamlit_app.py` is the browser interface and keeps game state per player session.

## Deploy on Streamlit Community Cloud

1. Create a new app from this repository.
2. Select the `main` branch.
3. Set the main file path to `streamlit_app.py`.
4. Deploy.

The app uses the question bank in `data/questions.py`; no external API or secrets are required.

## Notes

- Current scores and progression are stored in the active Streamlit session. They reset when a new session starts; there is no shared online leaderboard.
- The terminal game remains available separately through `python wordle.py`.
