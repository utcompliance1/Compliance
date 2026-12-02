# Audit of JEV's 26 additional acceptances

**JEV added 26 accepted appeals beyond DistilBERT's 0.90 cutoff: 18 matched the recorded outcome and eight did not (69.2% accuracy).** The added subset does not meet the 90% target, even though the full hybrid does. The useful pattern is evidence connecting an acute condition to the requested intensity and time period. The recurring risks are treating treatment history as treatment failure, letting severity stand in for setting-specific necessity, and letting later stability erase earlier deterioration or monitoring needs.

This is an offline case audit of the latest best run, not a new model experiment. No JEV calls, threshold changes, or xverifier tests were performed. “Correct” means agreement with the recorded IMR decision; this audit does not independently determine medical necessity or establish why the reviewer reached that decision.

## Scope and reconstruction

The cohort is selected from the [saved routing decisions](../../../../../../distilbert/selective-automation/pass13/evaluation_decisions.csv): `route == automate` and `distilbert_probability < 0.90`. All 26 have an eligible JEV outcome with selected-class probability at least 0.875. These are genuinely additional acceptances, not the 135 cases where JEV supplied an outcome on a case already above DistilBERT's cutoff.

| Group | Accepted | Correct | Errors | Accuracy | Coverage of 1,200 cases |
| --- | ---: | ---: | ---: | ---: | ---: |
| DistilBERT alone, cutoff 0.90 | 515 | 485 | 30 | 94.17% | 42.92% |
| Newly accepted by JEV | 26 | 18 | 8 | 69.23% | +2.17 percentage points |
| Full frozen hybrid | 541 | 502 | 39 | 92.79% | 45.08% |

DistilBERT alone already meets the overall 25% acceptance / 90% accuracy target on these same cases. The hybrid has greater coverage, but its overall 92.79% accuracy should not be presented as the accuracy of JEV's incremental contribution.

The arithmetic includes **one separate harmful override**, row 73267: it was already accepted by DistilBERT, whose prediction matched the label, but JEV replaced it with the wrong outcome. Thus the hybrid adds **17 net correct decisions and nine errors** relative to DistilBERT-only: `485 + 18 − 1 = 502`. Row 73267 is outside this 26-case audit; do not confuse override effects with added coverage.

The 26-case accuracy has an approximate 95% Wilson interval of **50.0%–83.5%**. This small, post hoc subgroup does not establish production accuracy. None of the 26 carries the saved literal-outcome-shortcut flag, although some summaries still contain reviewer-style conclusions.

| JEV prediction among the 26 | Correct | Errors | Accuracy |
| --- | ---: | ---: | ---: |
| Upheld | 7 | 3 | 70.0% |
| Overturned | 11 | 5 | 68.8% |

## How to read the explanations

**We reconstruct the logic from the summaries.** Each case below includes an audit explanation of why the model's decision is plausible, what evidence supports that explanation, and what may have gone wrong. These are our hypotheses, not claims that we recovered JEV's internal reasoning.

The [saved JEV outputs](../../../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl) contain the selected label, probabilities, confidence, model and usage metadata. They contain **no narrative reasons or evidence citations for any of the 26 cases**. Consequently the saved basis is marked **unknown**, while our reconstructed explanations are supplied explicitly. The quotes are exact passages from the `text` supplied to JEV, selected by the auditor. We cannot truthfully call them passages that JEV demonstrably relied on. No `full_text` reviewer rationale was consulted.

The [specialist prompt](../../../../../../distilbert/selective-automation/pass13/jev_prompt.json) asked about intensity-of-care appeals, distinguishing stability/lower-intensity suitability from acute danger, severe impairment or documented failure of lower care. These categories guide the audit; they are not validated causal explanations.

## Comparison 1: documented treatment failure versus treatment history

### Correct Overturned: row 72215, nasal abscess and facial cellulitis

JEV predicted Overturned with probability **0.88**; the recorded outcome was Overturned. DistilBERT was below cutoff at **0.6216**.

> He presented to the emergency room with a recurrence of a left nostril abscess and facial cellulitis after non-response to outpatient treatment with amoxicillin.

> Inflammatory markers C-Reactive Protein (72) and WBC (white blood cells) (17.9) were markedly elevated.

**Our explanation:** the text explicitly connects a named outpatient treatment to non-response, with recurrence and current abnormal findings. A conclusion that prior outpatient treatment did not resolve the problem is supported by the words in the summary. Treatment duration and adequacy are not specified, so those details must not be invented. Saved model basis: **unknown**.

### Incorrect Overturned: row 73098, continued residential mental health care

JEV predicted Overturned with probability **0.92**; the recorded outcome was Upheld. DistilBERT was below cutoff at **0.5292**.

> The health plan denied the ongoing residential mental health stay.

> The patient has a history of outpatient and partial hospital program (PHP) mental health treatment with therapy and medication, and counseling for the substance use disorders.

**Our explanation:** serious symptoms plus prior outpatient/PHP treatment can suggest a story in which lower care failed and residential care was needed. But the quoted sentence establishes only a treatment history: it does **not** document the response, an adequate trial, or failure. The appeal is also about an **ongoing stay**; the saved summary does not clearly tie the earlier crisis to the denied continued-stay period. The input ends mid-sentence. The model may have made either leap, but this is a hypothesis, not a stored explanation. Saved model basis: **unknown**.

**Candidate xverifier check:** when a proposed explanation says “failed outpatient treatment,” require an exact treatment-response span. Distinguish `explicit non-response`, `treatment attempted / response unspecified`, and `no relevant treatment history`. Separately identify whether the dispute is initial admission or continued stay. Missing evidence should support review, not an invented denial outcome.

## Comparison 2: the same severe lab value does not settle the care setting

Both rows 72806 and 71646 report hemoglobin **4.4**, and JEV chose Overturned in both.

- **72806 — correct:** “Gynecology was consulted, and the patient had large amounts of vaginal bleeding during the evaluation and became less stable.” The summary also states: “She was given Tranexamic acid and Provera emergently.” Our explanation is that ongoing bleeding and deterioration add a time-specific escalation narrative to the severe lab value.
- **71646 — error:** “The patient was admitted and treated with intravenous one liter normal saline (NS) bolus, pantoprazole 80 milligrams (mg) intravenously, and four units of packed red blood cells (pRBCs).” Our explanation is that severity and substantial treatment may have been treated as sufficient evidence for inpatient status. The summary does not explain why the recorded outcome is Upheld, so we cannot prove that this is the actual reason for the mismatch.

This pair rules out a simple inference that a sufficiently severe lab value or number of transfused units always identifies the right historical outcome. The distinction to test is **evidence for the particular setting and period**, not a new medical threshold invented from two cases.

## Comparison 3: stability before evaluation versus improvement after treatment

- **73870 — correct Upheld:** “By the time patient reached ED tremors had resolved.” The text also explicitly states that the patient was stable and without complaint. Our explanation is resolution before evaluation without an ongoing symptom-based need.
- **71217 — incorrect Upheld:** “The patient remained afebrile, hemodynamically stable and clinically improved.” But the same summary states that the abscess worsened despite a course of oral antibiotics before admission. Our explanation is that the reassuring later course may have overshadowed the earlier non-response and the intervening treatment.

The two other wrong Upheld calls also need more than a stability keyword: **71897** describes postoperative airway monitoring and **73674** includes a hematologist's daily platelet monitoring recommendation. Stable condition does not, by itself, resolve a monitoring indication. These are hypotheses about missed distinctions; no saved reason proves that JEV ignored them.

## Patterns across the 18 correct calls and eight errors

### Where the specialist appears to earn coverage

The **11 correct Overturned** calls are 71637, 71776, 72213, 72215, 72232, 72469, 72806, 72849, 73459, 73792 and 73820. Useful recurring material includes:

- An identified acute finding plus a management need: symptomatic conduction block/pacemaker, acute infarct/neurologic monitoring, respiratory distress/escalating support (71637, 72213, 73820).
- Explicit non-response or persistent deterioration: amoxicillin non-response, persistent symptoms despite ED fluid boluses, hypotension and falling hemoglobin (72215, 72232, 72469). These are different settings and must not all be renamed “outpatient failure.”
- A temporal course: ongoing bleeding with reduced stability, readmission after incomplete recovery, rising cardiac biomarkers (72806, 73459, 73792).

The **seven correct Upheld** calls are 71402, 71628, 72490, 72864, 72977, 73017 and 73870. They contain explicit improvement, resolution, conservative management or normal findings, rather than only missing abnormalities. Some still contain conflicting findings or improvement after treatment; correctness does not make every proposed rationale sound.

### Where it appears to overreach

The **five wrong Overturned** calls are 71646, 71733, 72137, 73098 and 73483. Our recurrent hypothesis is that acute severity, a procedure delivered, or a serious treatment history was allowed to stand in for evidence about the requested setting or period. Two specific examples support a narrower “attempted is not failed” check: **72137** says an epidural was received and Advil tried, while **73098** lists outpatient/PHP treatment history. Neither documents response to those treatments in the supplied summary.

However, **71733 really does document poor response** to albuterol and persistent distress, and still has a wrong prediction. A verifier cannot solve this group by simply checking for the word “failure.” It must preserve genuine evidence and assess whether the explanation makes an unsupported setting/time inference. Several inputs also end mid-sentence, limiting what any verifier can establish.

The **three wrong Upheld** calls are 71217, 71897 and 73674. Each contains reassuring findings alongside evidence that complicates a lower-intensity interpretation: earlier treatment non-response, postoperative airway monitoring, or hematology monitoring. Our proposed failure mode is **overgeneralizing stability**, not proof that JEV actually used a stability-only explanation.

### Checks that are insufficient on their own

- **Model agreement:** JEV and below-cutoff DistilBERT agree on 18 of the 26: 14 correct and four wrong (**77.8%**). On the eight disagreements JEV is right four times and wrong four times. Requiring agreement alone would still miss 90% in this subgroup.
- **Forced DistilBERT predictions:** ignoring its cutoff, DistilBERT also matches **18/26** labels. JEV fixes four of those low-confidence predictions and breaks four others. This does not validate accepting the below-cutoff DistilBERT group; it shows JEV's extra confidence is not evidence of superior subgroup accuracy.
- **Very high JEV scores:** wrong predictions range from **0.89 to 1.00** selected-class probability. Both correct row 73870 and incorrect row 71897 have probability **1.00**. Confidence is not a substitute for evidence verification.
- **Missing outcome words:** all 26 have `has_shortcut=False`, but row 71637 still says “The patient met criteria for inpatient admission.” A simple outcome-word filter does not remove all reviewer-style cues.

## Treatment-response evidence ledger

| Row | What the text supports | What must not be inferred | JEV result |
| --- | --- | --- | --- |
| 72215 | Explicit non-response to outpatient amoxicillin | Unstated course duration or adequacy | Correct Overturned |
| 71217 | Worsening despite a course of oral antibiotics | Later improvement proves no initial need | Wrong Upheld |
| 71733 | Poor response to albuterol; continued distress after ED treatment | The evidence was merely treatment attempted | Wrong Overturned |
| 72232 | Symptoms persisted despite several ED IV boluses | A documented failed outpatient regimen | Correct Overturned |
| 73098 | History of outpatient and PHP care | Those therapies failed, or current denied days retain the initial crisis | Wrong Overturned |
| 72137 | Prior epidural; Advil tried | Adequate conservative therapy failed | Wrong Overturned |
| 72490 | Antibiotic course completed a month earlier | That course failed this episode | Correct Upheld |
| 73459 | Readmission after reported premature discharge; further diuresis | Failure of an outpatient medication regimen | Correct Overturned |
| 73792 | Stopped follow-up/medication context | Medication ineffective despite use | Correct Overturned |

## Proposed xverifier tests

These are **test specifications**, not measured improvements. They should be tested against a frozen baseline on new cases, not presented as rules proven by these 26 inspected labels.

| Test | Verifier output to request | Positive / contrast cases from this audit | Action to evaluate |
| --- | --- | --- | --- |
| Treatment-response grounding | Exact treatment, setting and response quote; explicit failure / attempt only / unknown | 72215 versus 73098 and 72137; 71733 is a genuine-response but wrong-outcome counterexample | Defer explanations asserting failure without a supporting response span; do not automatically reverse the outcome |
| Chronology | Admission condition, intervention, response, discharge condition, each with a quote or unknown | 71217 versus 73870; 73820 has recovery after acute support | Flag a justification that uses later recovery to deny earlier need |
| Setting and time-window match | Requested service and initial admission / continued stay; dates if actually provided | 73098 ongoing stay; 72137 surgery versus inpatient status; 71646 versus 72806 | Defer when the explanation proves treatment need but not the disputed setting/period |
| Counterevidence coverage | Most relevant quoted fact opposing the proposed outcome, or explicitly unknown | 71217 oral-antibiotic non-response; 71897 monitoring; 73674 daily counts; correct 71628 recurrent rhythm finding | Test whether unresolved counterevidence predicts error; require balanced review rather than a supportive excerpt only |
| Summary completeness and provenance | Missing/truncated sections; direct observations versus reviewer assertions | 73483 cutoff lab list, 71733 incomplete course, 71637 criteria assertion | Defer when a required fact is missing; test with and without reviewer-style assertions |
| Severity versus care-setting justification | Quote establishing severity and a separate quote tying it to requested intensity, or mark the second missing | 72806 versus 71646; nonoperative 72469 versus 72864 | Avoid a broad “serious disease means admission” shortcut |

### Applying these hypotheses to the existing xverifier

The repository's [original JEV/xverifier pilot](../../../../../../original-implementation-results/jev-xverifier/RESULTS.md) uses MiniLM text embeddings, a linear correctness probe and Venn–Abers calibration; it does not currently emit the evidence checks listed above. First test the existing verifier's error ranking and accepted accuracy within annotated groups such as attempt-only treatment history, temporal mismatch, and monitoring need. Then, as a separate experimental extension, compare adding label-free evidence features from a span-grounding component against the unchanged embedding-only baseline. The table specifies information that component or an auditor should extract; it is not a claim about existing xverifier capabilities.

A future explain-then-verify pipeline should log a concise proposed justification and exact evidence spans; xverifier can then check whether each claim is supported, contradicted or unknown. That would be **new output**, not recovered reasoning from this run. Keep prediction-time verifier inputs blind to the recorded outcome. Supervised fitting and calibration may use labels on their own disjoint data, as the existing xverifier requires. Use independent clinician/auditor annotations for claim support where needed; historical decision labels alone do not tell us whether a quoted factual claim is valid.

For evaluation, freeze candidate checks before a fresh **>500-case** batch, preserve a separate calibration set, and report: acceptance and accuracy overall; acceptance and accuracy for the **newly added cases**; overlap overrides; errors caught and correct cases unnecessarily deferred; and uncertainty intervals. Do not reuse this inspected 26-case group as an independent test or choose ID-specific exceptions. A verifier that merely removes all 26 loses the entire extra coverage and has not demonstrated a useful selection method.

## Complete case index

`p(JEV)` is the selected-class probability used by the routing policy, not the API's separate `confidence` field. Ground truth is the recorded outcome. Each case's quotes and our reconstructed explanation follow the index.

| Row | JEV | Recorded outcome | Result | p(JEV) | DistilBERT / probability | Saved reason |
| --- | --- | --- | --- | ---: | --- | --- |
{{CASE_TABLE}}

## Case-by-case explanations and evidence

{{CASE_DETAILS}}

## Sources and reproducibility

- [Canonical saved routing decisions](../../../../../../distilbert/selective-automation/pass13/evaluation_decisions.csv), joined by `row_id`.
- [Saved JEV outputs](../../../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl), with JSONL line links in each case.
- [Frozen prompt](../../../../../../distilbert/selective-automation/pass13/jev_prompt.json) and [rule](../../../../../../distilbert/selective-automation/pass13/rule.json).
- Local input manifest: `jev/full-test-focused/jev_sample.json`, using only `sample[].text` and the recorded decision. This large local source may not be included in a Git checkout. Each quoted passage is checked as an exact substring of its row's input text. Source hashes are in [audit_verification.json](audit_verification.json).
- [build_audit.py](build_audit.py) contains the manually authored case annotations and reconstructs the README from [README.template.md](README.template.md). It checks the cohort, labels, thresholds, absence of saved reasons, quote substrings, baseline counts and harmful override. The manual explanations are hypothesis generation, not blinded annotation or model-provided rationale.

From the repository root:

```bash
python3 'jev/selective-automation/best run/additional-coverage-audit/build_audit.py'
```

No model is trained or called by this command. It reproduces the audit from saved artifacts; it does not validate xverifier or establish a causal explanation for any historical outcome.
