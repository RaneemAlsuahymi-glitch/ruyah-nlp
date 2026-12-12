"""Import hand-cut clips of one story's recording (made with speech.BATCH = True in notebook Part D1).

Cut app/static/audio/batch/<story>.wav at the pauses into numbered files 01.wav, 02.wav, ... in the order of
app/static/audio/batch/<story>_sentences.txt (for example with Audacity: a label per sentence named 01, 02, ...,
then File > Export > Export Multiple, split by labels, named by label). Then run:
    python app/import_clips.py s1 path/to/folder_with_numbered_wavs
Each file is copied to app/static/audio/voice/ under the name the app looks for.
"""
import json, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from speech import speech_groups, clip_name

ROOT = Path(__file__).resolve().parent.parent
story, folder = sys.argv[1], Path(sys.argv[2])
stories = json.load(open(ROOT / "data/stories.json", encoding="utf-8"))
questions = json.load(open(ROOT / "data/questions.json", encoding="utf-8"))
texts = dict(speech_groups(stories, questions))[story]
out = ROOT / "app/static/audio/voice"; out.mkdir(parents=True, exist_ok=True)
done = 0
for i, t in enumerate(texts, 1):
    src = folder / f"{i:02d}.wav"
    if src.exists():
        shutil.copyfile(src, out / clip_name(t)); done += 1
    else:
        print("missing", src.name, "->", t[:60])
print(f"{story}: imported {done} of {len(texts)} clips")
