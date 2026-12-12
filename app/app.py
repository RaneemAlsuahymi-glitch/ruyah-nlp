"""Ruyah (رُؤية) web prototype.

Run from the repository folder:
    pip install -r requirements.txt
    python app/app.py
then open http://127.0.0.1:5000 in Google Chrome.

- Stories and questions: data/stories.json and data/questions.json (the reviewed data from the notebook).
- Narration: app/static/audio/<story>_p<page>.wav (Gemini TTS, notebook Part D1); pages without audio use the browser's voice.
- Illustrations: app/static/img/<story>.jpg (cover) and app/static/img/<story>_page_<0-2>.jpg; a page without a picture shows the cover.
- The child's spoken answer is mapped to an option with the method selected in the notebook (results/summary.json).
  The Gemini method needs the GEMINI_API_KEY environment variable and uses TF-IDF if the key is missing.
- All feedback is pre-written; nothing is generated while the child uses the app.
"""
import json, os, re
from pathlib import Path
import numpy as np
from flask import Flask, jsonify, request, render_template, url_for
from sklearn.feature_extraction.text import TfidfVectorizer

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"
stories = json.load(open(ROOT / "data/stories.json", encoding="utf-8"))
questions = json.load(open(ROOT / "data/questions.json", encoding="utf-8"))
QMAP = {q["qid"]: q for q in questions}
for s in stories:                     # same page split as the notebook (3 nearly equal parts)
    if "pages" not in s:
        s["pages"] = [" ".join(p) for p in np.array_split(np.array(s["sentences"], dtype=object), 3) if len(p)]

_summary_path = ROOT / "results/summary.json"
_summary = json.load(open(_summary_path, encoding="utf-8")) if _summary_path.exists() else {}
THRESHOLD = _summary.get("tfidf_threshold", 0.25)
METHOD = _summary.get("selected_method", "TF-IDF")
MODEL = _summary.get("model", "gemini-3.8-flash")

# same normalization as the notebook (CAMeL Tools if installed, otherwise the same rules with a regex)
try:
    from camel_tools.utils.normalize import normalize_alef_ar, normalize_alef_maksura_ar, normalize_teh_marbuta_ar
    from camel_tools.utils.dediac import dediac_ar
    def camel_norm(t): return normalize_teh_marbuta_ar(normalize_alef_maksura_ar(normalize_alef_ar(dediac_ar(t))))
except Exception:
    def camel_norm(t):
        t = re.sub(r"[ً-ْـ]", "", t); t = re.sub("[إأآ]", "ا", t)
        return t.replace("ى", "ي").replace("ة", "ه")

def normalize(t):
    t = camel_norm(str(t)).replace("ـ", "")
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", t)).strip()

# Same vocabulary as the evaluated model: option texts + the dev answers listed in summary.json
_dev_ids = set(_summary.get("dev_answer_ids", []))
_dev_texts = []
if _dev_ids and (ROOT / "data/answers.csv").exists():
    import csv
    with open(ROOT / "data/answers.csv", encoding="utf-8") as f:
        _dev_texts = [r["answer"] for r in csv.DictReader(f) if r["answer_id"] in _dev_ids]
vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)).fit(
    [normalize(o) for q in questions for o in q["options"]] + [normalize(a) for a in _dev_texts])

def method_simple(answer, options):
    n = normalize(answer)
    for i, o in enumerate(options):
        no = normalize(o)
        if n == no or (len(n) >= 3 and (n in no or no in n)):
            return i
    return -1

def method_tfidf(answer, options):
    sims = (vec.transform([normalize(o) for o in options]) @ vec.transform([normalize(answer)]).T).toarray().ravel()
    return int(sims.argmax()) if sims.max() >= THRESHOLD else -1

def method_gemini(answer, q):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    try:
        from google import genai
        prompt = ("A child aged 5 to 9 answered a multiple-choice comprehension question about a story by speaking. "
                  "The answer may be in Modern Standard Arabic or in dialect. Decide which option the child means. "
                  "Answer 1, 2 or 3 for the option number, or 0 if the answer is unclear or does not match any option.\n"
                  f"Question: {q['question']}\nOptions: " + " ".join(f"{i + 1}) {o}" for i, o in enumerate(q["options"])) +
                  f"\nChild: {answer}\nReply with the number only.")
        r = genai.Client(api_key=key).models.generate_content(model=MODEL, contents=prompt, config={"temperature": 0.0})
        m = re.search(r"[0-3]", r.text or "")
        return int(m.group()) - 1 if m else -1
    except Exception:
        return None

def understand(answer, q):
    """Returns the option index (0-2), or -1 if the answer is unclear."""
    if not normalize(answer):
        return -1
    if METHOD == "Gemini":
        g = method_gemini(answer, q)
        if g is not None:
            return g
    if METHOD == "Simple matching":
        return method_simple(answer, q["options"])
    return method_tfidf(answer, q["options"])

# Pre-written feedback. Correct: descriptive praise that names the answer. Wrong: the correct answer is modelled,
# then the child taps it (active response) and hears short praise.
FEEDBACK = {"correct": "أحسنت! «{answer}» هي الإجابة الصحيحة.",
            "wrong": "شكرًا على إجابتك. الإجابة الصحيحة: {answer}",
            "unclear": "لم أفهم إجابتك. يمكنك أن تحاول مرة أخرى أو تضغط على إجابة.",
            "practice": "اضغط على الإجابة الصحيحة.",
            "practice_done": "أحسنت!"}

app = Flask(__name__)

def static_url(rel):
    return url_for("static", filename=rel) if (STATIC / rel).exists() else None

@app.route("/")
def index():
    covers = {s["id"]: static_url(f'img/{s["id"]}.jpg') for s in stories}
    page_images = {s["id"]: [static_url(f'img/{s["id"]}_page_{i}.jpg') for i in range(len(s["pages"]))] for s in stories}
    audio = {s["id"]: [static_url(f'audio/{s["id"]}_p{i}.wav') for i in range(len(s["pages"]))] for s in stories}
    stars = {k: static_url(f"img/star_{k}.png") for k in ["main", "wave", "think", "calm"]}
    return render_template("index.html", stories=stories, questions=questions, covers=covers,
                           page_images=page_images, audio=audio, stars=stars)

@app.route("/api/answer", methods=["POST"])
def answer():
    d = request.get_json(silent=True)
    if not isinstance(d, dict) or not isinstance(d.get("qid"), str):
        return jsonify(error="invalid request"), 400
    q = QMAP.get(d["qid"])
    if q is None:
        return jsonify(error="unknown question"), 400
    idx = d.get("idx")
    if idx is None:
        idx = understand(str(d.get("text", "")), q)
    elif type(idx) is not int or not 0 <= idx < len(q["options"]):
        return jsonify(error="invalid option"), 400
    status = "unclear" if idx == -1 else ("correct" if idx == q["answer_idx"] else "wrong")
    text = FEEDBACK[status].format(answer=q["options"][q["answer_idx"]])
    return jsonify(status=status, chosen=idx, feedback=text, method=METHOD,
                   practice=FEEDBACK["practice"] if status == "wrong" else None, practice_done=FEEDBACK["practice_done"])

if __name__ == "__main__":
    app.run(host=os.getenv("RUYAH_HOST", "127.0.0.1"), port=int(os.getenv("PORT", "5000")))
