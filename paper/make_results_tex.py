"""Writes paper/results_macros.tex from results/summary.json and copies the figures to paper/figures/.
Run from the repository folder:  python paper/make_results_tex.py
The sentences that interpret the results are in paper/findings.tex (created with red placeholders if missing)."""
import json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = json.load(open(ROOT / "results/summary.json", encoding="utf-8"))
out = []
def m(name, val): out.append(f"\\newcommand{{\\{name}}}{{{val}}}")
f2 = lambda x: "--" if x is None or x != x else f"{x:.2f}"   # "--": kappa undefined (one category only)

comp = {r["method"]: r for r in S["answer_comparison"]}
best = max(S["answer_comparison"], key=lambda r: r["macro_F1"])
q = S["quality"]
m("NTest", S["n_test"]); m("NTestMsa", S["n_test_msa"]); m("NTestDialect", S["n_test_dialect"])
m("NStories", S["n_stories"]); m("NAnswers", S["n_answers"]); m("NQuestions", S["n_questions"]); m("Threshold", f2(S["tfidf_threshold"]))
m("BestMethod", best["method"]); m("SelectedMethod", S["selected_method"]); m("BestFone", f2(best["macro_F1"])); m("SimpleFone", f2(comp["Simple matching"]["macro_F1"]))
m("StoryDescPct", f"{q['do_qualified_%']:.0f}"); m("StorySafePct", f"{q['ss_qualified_%']:.0f}"); m("StorySC", f"{q['sc_mean_1_5']:.1f}"); m("QAcceptPct", f"{q['acceptable_%']:.0f}")
m("AvgSentences", f"{S['story_stats']['sentences']:.1f}"); m("AvgWordsPerSentence", f"{S['story_stats']['words_per_sentence']:.1f}")
m("NDialect", S["answers_by_variety"].get("dialect", 0)); m("NMsa", S["answers_by_variety"].get("msa", 0))
m("NRevLabels", S["revised"]["answer_labels"])

rows = []
for r in S["answer_comparison"]:
    fone = f"\\textbf{{{f2(r['macro_F1'])}}}" if r is best else f2(r["macro_F1"])
    rows.append(f"{r['method']} & {f2(r['accuracy'])} & {fone} & {f2(r['macro_F1_msa'])} & {f2(r['macro_F1_dialect'])} \\\\")
m("MainTableRows", "\n".join(rows))
names = [("sc_mean_1_5", "Stories: structural clarity (1--5)", "{:.1f}"),
         ("do_qualified_%", "Stories: descriptive orientation (\\%)", "{:.0f}"),
         ("ss_qualified_%", "Stories: situational safety (\\%)", "{:.0f}"),
         ("cultural_fit_%", "Stories: fit Arab culture (\\%)", "{:.0f}"),
         ("clarity_%", "Questions: clear (\\%)", "{:.0f}"),
         ("answerable_%", "Questions: answerable from the story (\\%)", "{:.0f}"),
         ("single_correct_%", "Questions: single correct option (\\%)", "{:.0f}"),
         ("plausible_distractors_%", "Questions: plausible distractors (\\%)", "{:.0f}"),
         ("acceptable_%", "Questions: acceptable, all four (\\%)", "{:.0f}")]
m("QualityTableRows", "\n".join(f"{lab} & {fmt.format(q[k])} \\\\" for k, lab, fmt in names))
m("KappaNote", " $^\\dagger$The second member rated the first five stories with an earlier four-item checklist (clarity 1--5, descriptive, safe, cultural fit); the first member's SS-GEN ratings are summarised the same way (rounded mean of the clarity items; safe when all situational-safety items are yes)." if S.get("story_checklist_rater2") == "earlier" else "")
m("KappaTableRows", "\n".join(f"{r['item'].replace('structural clarity (1-5, weighted)', 'clarity (weighted)').replace(' (earlier checklist, weighted)', ' (weighted)$^\\dagger$').replace(' (earlier checklist)', '$^\\dagger$')} & {r['n']} & {f2(r['kappa'])} & {r['agreement_%']:.0f} \\\\" for r in S["kappa"]))

findings = ROOT / "paper/findings.tex"
if not findings.exists():
    keys = ["DataFinding", "MainFinding", "ErrorAnalysis", "QualityFinding", "KappaFinding", "ConclusionFinding"]
    findings.write_text("".join(f"\\newcommand{{\\{k}}}{{\\textbf{{[{k}: to be written from the results]}}}}\n" for k in keys), encoding="utf-8")
out.append("\\input{findings}")
(ROOT / "paper/results_macros.tex").write_text("\n".join(out) + "\n", encoding="utf-8")

(ROOT / "paper/figures").mkdir(exist_ok=True)
for f in ["fig_data.png", "fig_confusion.png", "fig_variety.png"]:
    if (ROOT / "results" / f).exists():
        shutil.copy(ROOT / "results" / f, ROOT / "paper/figures" / f)
print("wrote paper/results_macros.tex")
