# Ruyah (رُؤية): Interactive Arabic Social Stories for Autistic Children

CS 463 – Natural Language Processing, Taibah University · Raneem Alsuhaymi, Hanaa Alsehli

Ruyah generates Arabic Social Stories in simplified Modern Standard Arabic with Gemini, generates multiple-choice comprehension questions about them, and understands the child's spoken answer. We compare four methods for the last task: simple matching (baseline), TF-IDF similarity, Gemini, and TF-IDF with five other ways of saying each option, generated once by Gemini from the questions and options only (it never sees the test answers). A web prototype shows each story as a narrated picture book and asks its questions.

## Reproduce our results in Google Colab
1. Open `Ruyah_tutorial.ipynb` in Colab (**File → Open notebook → GitHub**, paste this repository's link).
2. Choose **Runtime → Run all**. The first cell clones this repository and installs the packages.
3. No API key is needed: all Gemini outputs and our review files are in the repository, so every step loads its saved output. The main result is printed in Section **C4** and saved to `results/answer_comparison.csv`. Section **C5** lets you type your own answer and see what each method understands.
4. To call Gemini again, add a Colab secret named `GEMINI_API_KEY` and delete the saved output of the step you want to rerun.

## Repository contents
| Path | Content |
|---|---|
| `Ruyah_tutorial.ipynb` | Step-by-step notebook: generation, review files, data exploration, evaluation, comparison, prototype assets |
| `data/situations.csv` | The six social situations |
| `data/fewshot_example.json` | Our example story and questions for few-shot question generation |
| `data/generated_stories.json`, `generated_questions.json`, `generated_answers.csv` | Gemini outputs before review |
| `review/rater1_*.xlsx`, `review/rater2_*.xlsx` | Our ratings, revisions, and labels (stories, questions, answers) |
| `data/stories.json`, `questions.json`, `answers.csv` | Final reviewed data |
| `data/gemini_predictions.csv` | Saved Gemini predictions for answer understanding |
| `data/image_prompts.md` | Illustration prompt for every picture-book page |
| `results/` | Tables, figures, and `summary.json` |
| `app/` | Flask web prototype (`app.py`, `templates/index.html`, illustrations in `static/img/`, recorded voice clips in `static/audio/voice/` for the sentences in `speech.py`: Gemini voice Leda: one recording per story in `static/audio/batch/`, cut into the 112 sentence clips in notebook Part D1b; any sentence without a clip is read by the browser's speech synthesis) |
| `paper/` | Paper source (ICML 2026 template) and the compiled `Ruyah_paper.pdf`. Compile `main.tex` with XeLaTeX (on Overleaf: Menu → Compiler → XeLaTeX) |

## Run the web prototype
```
pip install -r requirements.txt
python app/app.py
```
Run the notebook first (or use the committed `data/` and `results/` files): the prototype reads `data/stories.json`, `data/questions.json`, and `results/summary.json`. Open http://127.0.0.1:5000 in Google Chrome. Answering by voice uses Chrome's speech recognition and needs microphone permission. The prototype uses the answer-understanding method selected on the development split in `results/summary.json`, with the same TF-IDF vocabulary and threshold as the notebook; if that method is Gemini, set the `GEMINI_API_KEY` environment variable (without it, the prototype uses TF-IDF + variants, the best method that needs no key).

## Data and ethics
All stories, questions, and answers were generated with Gemini and reviewed by us, or written by us. No children's data were collected, and no children or specialists took part in the evaluation.
