"""Everything the prototype says aloud, in one place.

The notebook (Part D1) records one audio clip for every text returned by speech_texts(), and the app plays the clip
whose file name is clip_name(text). Keeping the texts here guarantees that the notebook records exactly what the app says.
"""
import hashlib

ENGINE = "gemini"                 # "gemini": Gemini text-to-speech (voice below); "edge": Microsoft Edge neural voice
GEMINI_VOICE = "Leda"             # one calm voice for the whole app (chosen by the team)
VOICE = "ar-SA-ZariyahNeural"     # used only when ENGINE == "edge"
RATE = "-12%"

# Pre-written feedback. Correct: descriptive praise that names the answer. Wrong: the correct answer is modelled,
# then the child taps it (active response) and hears short praise.
FEEDBACK = {"correct": "أحسنت! «{answer}» هي الإجابة الصحيحة.",
            "wrong": "شكرًا على إجابتك. الإجابة الصحيحة: {answer}",
            "unclear": "لم أفهم إجابتك. يمكنك أن تحاول مرة أخرى أو تضغط على إجابة.",
            "practice": "اضغط على الإجابة الصحيحة.",
            "practice_done": "أحسنت!"}
STORY_DONE = "أحسنت! أنهيت القصة."


def clip_name(text):
    """File name of the recording of `text` (.wav for Gemini, .mp3 for Edge)."""
    return hashlib.md5(text.strip().encode("utf-8")).hexdigest()[:16] + (".wav" if ENGINE == "gemini" else ".mp3")


def question_text(q):
    return q["question"] + ". " + "، ".join(q["options"])


def speech_texts(stories, questions):
    """Every sentence the app can say, in the exact form the page passes to say()."""
    # story by story (pages, then its questions and feedback), so a partial recording covers whole stories first
    texts = []
    for s in stories:
        texts += s["pages"]
        for q in [q for q in questions if q["story_id"] == s["id"]]:
            right = q["options"][q["answer_idx"]]
            texts += [question_text(q),
                      FEEDBACK["correct"].format(answer=right),
                      FEEDBACK["wrong"].format(answer=right) + ". " + FEEDBACK["practice"]]
        if s is stories[0]:
            texts += [FEEDBACK["unclear"], FEEDBACK["practice"], FEEDBACK["practice_done"], STORY_DONE]
    return list(dict.fromkeys(t.strip() for t in texts))
