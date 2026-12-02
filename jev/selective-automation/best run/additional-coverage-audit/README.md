# Audit of JEV's 26 additional acceptances

**JEV added 26 accepted appeals beyond DistilBERT's 0.90 cutoff: 18 matched the recorded outcome and eight did not (69.2% accuracy).** The added subset does not meet the 90% target, even though the full hybrid does. The useful pattern is evidence connecting an acute condition to the requested intensity and time period. The recurring risks are treating treatment history as treatment failure, letting severity stand in for setting-specific necessity, and letting later stability erase earlier deterioration or monitoring needs.

This is an offline case audit of the latest best run, not a new model experiment. No JEV calls, threshold changes, or xverifier tests were performed. “Correct” means agreement with the recorded IMR decision; this audit does not independently determine medical necessity or establish why the reviewer reached that decision.

## Scope and reconstruction

The cohort is selected from the [saved routing decisions](../../../../distilbert/selective-automation/pass13/evaluation_decisions.csv): `route == automate` and `distilbert_probability < 0.90`. All 26 have an eligible JEV outcome with selected-class probability at least 0.875. These are genuinely additional acceptances, not the 135 cases where JEV supplied an outcome on a case already above DistilBERT's cutoff.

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

The [saved JEV outputs](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl) contain the selected label, probabilities, confidence, model and usage metadata. They contain **no narrative reasons or evidence citations for any of the 26 cases**. Consequently the saved basis is marked **unknown**, while our reconstructed explanations are supplied explicitly. The quotes are exact passages from the `text` supplied to JEV, selected by the auditor. We cannot truthfully call them passages that JEV demonstrably relied on. No `full_text` reviewer rationale was consulted.

The [specialist prompt](../../../../distilbert/selective-automation/pass13/jev_prompt.json) asked about intensity-of-care appeals, distinguishing stability/lower-intensity suitability from acute danger, severe impairment or documented failure of lower care. These categories guide the audit; they are not validated causal explanations.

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

The repository's [original JEV/xverifier pilot](../../../../original-implementation-results/jev-xverifier/RESULTS.md) uses MiniLM text embeddings, a linear correctness probe and Venn–Abers calibration; it does not currently emit the evidence checks listed above. First test the existing verifier's error ranking and accepted accuracy within annotated groups such as attempt-only treatment history, temporal mismatch, and monitoring need. Then, as a separate experimental extension, compare adding label-free evidence features from a span-grounding component against the unchanged embedding-only baseline. The table specifies information that component or an auditor should extract; it is not a claim about existing xverifier capabilities.

A future explain-then-verify pipeline should log a concise proposed justification and exact evidence spans; xverifier can then check whether each claim is supported, contradicted or unknown. That would be **new output**, not recovered reasoning from this run. Keep prediction-time verifier inputs blind to the recorded outcome. Supervised fitting and calibration may use labels on their own disjoint data, as the existing xverifier requires. Use independent clinician/auditor annotations for claim support where needed; historical decision labels alone do not tell us whether a quoted factual claim is valid.

For evaluation, freeze candidate checks before a fresh **>500-case** batch, preserve a separate calibration set, and report: acceptance and accuracy overall; acceptance and accuracy for the **newly added cases**; overlap overrides; errors caught and correct cases unnecessarily deferred; and uncertainty intervals. Do not reuse this inspected 26-case group as an independent test or choose ID-specific exceptions. A verifier that merely removes all 26 loses the entire extra coverage and has not demonstrated a useful selection method.

## Complete case index

`p(JEV)` is the selected-class probability used by the routing policy, not the API's separate `confidence` field. Ground truth is the recorded outcome. Each case's quotes and our reconstructed explanation follow the index.

| Row | JEV | Recorded outcome | Result | p(JEV) | DistilBERT / probability | Saved reason |
| --- | --- | --- | --- | ---: | --- | --- |
| [71217](#case-71217) | Upheld | Overturned | Error | 0.960 | Overturned / 0.8820 | Unknown |
| [71402](#case-71402) | Upheld | Upheld | Correct | 0.980 | Upheld / 0.6554 | Unknown |
| [71628](#case-71628) | Upheld | Upheld | Correct | 0.880 | Upheld / 0.6852 | Unknown |
| [71637](#case-71637) | Overturned | Overturned | Correct | 0.920 | Upheld / 0.8031 | Unknown |
| [71646](#case-71646) | Overturned | Upheld | Error | 0.980 | Upheld / 0.7424 | Unknown |
| [71733](#case-71733) | Overturned | Upheld | Error | 0.950 | Overturned / 0.6476 | Unknown |
| [71776](#case-71776) | Overturned | Overturned | Correct | 0.940 | Upheld / 0.6650 | Unknown |
| [71897](#case-71897) | Upheld | Overturned | Error | 1.000 | Upheld / 0.8418 | Unknown |
| [72137](#case-72137) | Overturned | Upheld | Error | 0.890 | Upheld / 0.8735 | Unknown |
| [72213](#case-72213) | Overturned | Overturned | Correct | 0.920 | Upheld / 0.6999 | Unknown |
| [72215](#case-72215) | Overturned | Overturned | Correct | 0.880 | Overturned / 0.6216 | Unknown |
| [72232](#case-72232) | Overturned | Overturned | Correct | 0.920 | Overturned / 0.6909 | Unknown |
| [72469](#case-72469) | Overturned | Overturned | Correct | 0.900 | Overturned / 0.7852 | Unknown |
| [72490](#case-72490) | Upheld | Upheld | Correct | 0.960 | Upheld / 0.6923 | Unknown |
| [72806](#case-72806) | Overturned | Overturned | Correct | 0.950 | Overturned / 0.6872 | Unknown |
| [72849](#case-72849) | Overturned | Overturned | Correct | 0.920 | Overturned / 0.8076 | Unknown |
| [72864](#case-72864) | Upheld | Upheld | Correct | 0.970 | Overturned / 0.5042 | Unknown |
| [72977](#case-72977) | Upheld | Upheld | Correct | 0.960 | Upheld / 0.5866 | Unknown |
| [73017](#case-73017) | Upheld | Upheld | Correct | 0.890 | Upheld / 0.8217 | Unknown |
| [73098](#case-73098) | Overturned | Upheld | Error | 0.920 | Overturned / 0.5292 | Unknown |
| [73459](#case-73459) | Overturned | Overturned | Correct | 0.880 | Overturned / 0.8933 | Unknown |
| [73483](#case-73483) | Overturned | Upheld | Error | 0.950 | Upheld / 0.7942 | Unknown |
| [73674](#case-73674) | Upheld | Overturned | Error | 0.950 | Upheld / 0.8571 | Unknown |
| [73792](#case-73792) | Overturned | Overturned | Correct | 0.970 | Overturned / 0.5495 | Unknown |
| [73820](#case-73820) | Overturned | Overturned | Correct | 0.990 | Overturned / 0.6629 | Unknown |
| [73870](#case-73870) | Upheld | Upheld | Correct | 1.000 | Upheld / 0.7917 | Unknown |

## Case-by-case explanations and evidence

<a id="case-71217"></a>
### 71217: Buttock abscess; later stability versus pre-admission deterioration

**JEV:** Upheld (selected probability 0.960); **recorded outcome:** Overturned — **error**. DistilBERT: Overturned (0.8820, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 40](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L40).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The patient remained afebrile, hemodynamically stable and clinically improved.

> According to the documentation, the patient presented with worsening left buttock abscess despite treatment by his primary care provider with a course of oral antibiotics.

**Our reconstructed explanation (inference):** JEV may have treated the eventual stability, lack of further surgery and oral discharge plan as signs that inpatient care was unnecessary. That reading gives too little weight to worsening despite oral antibiotics before admission and improvement after inpatient treatment.

**Evidence check:** The summary explicitly documents worsening despite an outpatient antibiotic course. It also describes stability after drainage and intravenous antibiotics. Treating later improvement as proof that admission was unnecessary would ignore chronology; whether JEV did so is unknown.

**Candidate verifier check:** Separate pre-admission non-response from post-treatment recovery; extract both rather than allowing a stability-only justification.

<a id="case-71402"></a>
### 71402: Gastroenteritis; resolved findings and tolerated intake

**JEV:** Upheld (selected probability 0.980); **recorded outcome:** Upheld — **correct**. DistilBERT: Upheld (0.6554, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 917](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L917).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The child was given an oral challenge of breast milk that he tolerated well.

> A second abdominal sonogram was performed showed resolution of the aforementioned target lesion.

> He remained hemodynamically stable and vomiting and diarrhea never recurred.

**Our reconstructed explanation (inference):** A plausible Upheld rationale is that the suspected obstruction resolved on repeat imaging, oral intake was tolerated, and symptoms did not recur. These concrete findings can make the requested intensive setting look unnecessary, though the original observation rationale still needs attention.

**Evidence check:** There are explicit recovery observations, including an oral challenge and repeat imaging, not merely an absence of listed symptoms. The summary also says he was admitted for hydration and observation and ends mid-word; the recorded Upheld label does not establish that every observation belongs to the admission decision point.

**Candidate verifier check:** Check when resolution was documented and preserve the initial imaging concern; do not generalize all recovery to lack of initial need.

<a id="case-71628"></a>
### 71628: Atrial fibrillation; conversion and later stability

**JEV:** Upheld (selected probability 0.880); **recorded outcome:** Upheld — **correct**. DistilBERT: Upheld (0.6852, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 90](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L90).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> It was reported that while being evaluated by Cardiology her rhythm spontaneously converted to sinus tachycardia; she was admitted to the telemetry unit.

> A repeat EKG was done that revealed atrial fibrillation.

> After a period of medical stability, the patient was discharged home.

**Our reconstructed explanation (inference):** The model may have read conversion after treatment and eventual stability as a short-lived rhythm problem manageable at lower intensity. That aligns with the label here, but recurrence on the repeat EKG means it is not a clean resolution-only example.

**Evidence check:** This correctly predicted Upheld case contains both improvement and recurrent atrial fibrillation. A selective quotation of conversion alone would omit contrary evidence.

**Candidate verifier check:** Extract recurrence and observation timing alongside improvement; distinguish temporary response from sustained resolution.

<a id="case-71637"></a>
### 71637: Syncope with documented conduction abnormality

**JEV:** Overturned (selected probability 0.920); **recorded outcome:** Overturned — **correct**. DistilBERT: Upheld (0.8031, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 58](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L58).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The patient had episodes of second-degree atrioventricular (AV) block with dizziness, pre-syncope, and syncope, which was not readily reversible and required permanent pacemaker implantation.

> The patient met criteria for inpatient admission.

**Our reconstructed explanation (inference):** Recurrent symptomatic conduction block, a stated lack of ready reversibility, and permanent pacemaker implantation give a coherent reason to favor the inpatient request. The explicit admission-criteria assertion may also make this historical summary unusually easy.

**Evidence check:** The summary connects an identified abnormality to symptoms and an intervention. It also contains reviewer-style language explicitly asserting admission criteria, which may simplify historical prediction but is not necessarily available at intake.

**Candidate verifier check:** Require concrete clinical evidence behind a necessity assertion; flag reviewer-style conclusions separately from primary observations.

<a id="case-71646"></a>
### 71646: Severe anemia and transfusion; wrong Overturned

**JEV:** Overturned (selected probability 0.980); **recorded outcome:** Upheld — **error**. DistilBERT: Upheld (0.7424, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 1070](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L1070).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> This is a female who was sent to the emergency room by Hematology due to a hemoglobin of 4.4.

> The patient was admitted and treated with intravenous one liter normal saline (NS) bolus, pantoprazole 80 milligrams (mg) intravenously, and four units of packed red blood cells (pRBCs).

**Our reconstructed explanation (inference):** A likely Overturned rationale is that hemoglobin 4.4, symptoms, possible gastrointestinal bleeding and four units of blood sound too serious for lower-intensity care. The possible mistake is substituting disease severity and treatment volume for proof of the disputed inpatient status; the summary does not establish why the recorded outcome differs.

**Evidence check:** The severe measurement and treatment are real in the input, yet the recorded outcome is Upheld. The summary does not explain the adjudication boundary between inpatient and another setting. This is not evidence that the lab value was fabricated or that the label is wrong.

**Candidate verifier check:** Do not equate serious disease or treatment delivered with proof of the requested setting. Ask whether the summary actually establishes that setting and the contested period.

<a id="case-71733"></a>
### 71733: Asthma with documented poor response; wrong Overturned

**JEV:** Overturned (selected probability 0.950); **recorded outcome:** Upheld — **error**. DistilBERT: Overturned (0.6476, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 549](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L549).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> one-day history of increasing wheezing poorly responsive to albuterol treatments.

> He continued to exhibit significant distress with retractions and poor air movement.

> The patient was admitted for ongoing management of acute on chronic asthma exacerbation with albuterol every two hours.

**Our reconstructed explanation (inference):** Persistent respiratory distress after bronchodilators and a need for frequent further treatment plausibly drove Overturned. This is not a mere attempted-treatment mistake: non-response is explicit. The unresolved issue is whether those facts justify the specific admission or period under review, especially with an incomplete course.

**Evidence check:** Unlike a mere treatment history, this text explicitly records poor response and persistent distress. JEV still disagrees with the Upheld outcome. The input ends mid-list, so the later course and precise disputed period are incomplete.

**Candidate verifier check:** A non-response extractor must mark this as documented; it must not relabel real evidence as unsupported just because the prediction was wrong. Test a separate completeness/setting-necessity check.

<a id="case-71776"></a>
### 71776: Metabolic derangement with anemia

**JEV:** Overturned (selected probability 0.940); **recorded outcome:** Overturned — **correct**. DistilBERT: Upheld (0.6650, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 474](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L474).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The patient was in diabetic ketoacidosis (DKA) versus hyperosmolar syndrome with a blood sugar (BS) of 541.

> The patient was given intravenous (IV) fluids, insulin and 2 units of packed red blood cells (PRBCs).

**Our reconstructed explanation (inference):** The combination of marked hyperglycemia, metabolic disturbance and severe anemia plausibly suggests a need for closely managed correction rather than simple discharge. That interpretation agrees with the outcome, although the setting requirement is not independently proven by this audit.

**Evidence check:** Concrete biochemical abnormalities and corrective treatments are supplied. The summary initially includes a differential diagnosis and ends mid-sentence; these uncertainties should remain visible even though the prediction matches the outcome.

**Candidate verifier check:** Keep observed values separate from definitive diagnosis and distinguish treatments received from proof of required setting.

<a id="case-71897"></a>
### 71897: Postoperative pediatric airway monitoring; wrong Upheld

**JEV:** Upheld (selected probability 1.000); **recorded outcome:** Overturned — **error**. DistilBERT: Upheld (0.8418, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 471](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L471).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> In the ER the patient was in stable condition.

> She was admitted to the medical surgical unit for pulse oximetry monitoring.

> She presented to the emergency room (ER) with complaints of shortness of breath (SOB) after trying an advancing diet.

**Our reconstructed explanation (inference):** Stable examination, normal postoperative scope, tolerating diet and outpatient speech follow-up plausibly led to Upheld. The potential blind spot is preventive airway monitoring after recent surgery: a patient can appear stable while the reason for monitoring remains relevant.

**Evidence check:** The text includes stability and normal postoperative findings, but also recent airway repair, dyspnea associated with diet advancement, and an explicit monitoring purpose. Whether monitoring required admission is not resolved by the word stable.

**Candidate verifier check:** Check whether the proposed rationale addresses the stated monitoring need and postoperative context instead of treating stable as dispositive.

<a id="case-72137"></a>
### 72137: Back pain, prior treatment attempts and surgery; wrong Overturned

**JEV:** Overturned (selected probability 0.890); **recorded outcome:** Upheld — **error**. DistilBERT: Upheld (0.8735, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 759](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L759).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> He had a history of chronic low back pain, for which he had seen a pain management specialist and had an epidural a few months prior. He had tried Advil.

> The patient was taken to surgery for L4-5 (fourth lumbar spine vertebra-fifth lumbar spine vertebra) discectomy.

**Our reconstructed explanation (inference):** Neurologic weakness, impaired walking, disc herniation and subsequent surgery plausibly made Overturned attractive. A second possible shortcut is converting prior epidural/Advil use into failed conservative care. The latter is unsupported because the response to those treatments is not stated.

**Evidence check:** An epidural and Advil are documented as attempted. Their response, adequacy and relevance to the current episode are not stated. Surgery occurred, but that alone does not explain the disputed inpatient status.

**Candidate verifier check:** Reject a proposed failed-outpatient-treatment claim based solely on had an epidural or tried Advil; separately verify the requested setting rather than only the procedure.

<a id="case-72213"></a>
### 72213: Stroke with an imaging finding and monitoring plan

**JEV:** Overturned (selected probability 0.920); **recorded outcome:** Overturned — **correct**. DistilBERT: Upheld (0.6999, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 76](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L76).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> Magnetic resonance imaging (MRI) of the brain was done and showed acute punctate infarct of the posterior limb of the left internal capsule.

> She was admitted for stroke management that includes frequent neurologic checks and telemetry.

**Our reconstructed explanation (inference):** An MRI-confirmed acute infarct plus frequent neurologic checks and telemetry supplies a concrete link between an acute finding and the requested management. That is a stronger rationale than symptoms of possible stroke alone.

**Evidence check:** The summary supplies an acute imaging finding and a specific management plan, rather than only a rule-out concern. It ends with an incomplete final phrase.

**Candidate verifier check:** Check whether a positive finding and monitoring plan are explicitly linked to the requested care; do not invent the missing conclusion.

<a id="case-72215"></a>
### 72215: Facial cellulitis with explicit outpatient non-response

**JEV:** Overturned (selected probability 0.880); **recorded outcome:** Overturned — **correct**. DistilBERT: Overturned (0.6216, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 495](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L495).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> He presented to the emergency room with a recurrence of a left nostril abscess and facial cellulitis after non-response to outpatient treatment with amoxicillin.

> Inflammatory markers C-Reactive Protein (72) and WBC (white blood cells) (17.9) were markedly elevated.

**Our reconstructed explanation (inference):** The most defensible reconstructed rationale is recurrence after explicitly documented non-response to amoxicillin, accompanied by elevated inflammatory markers. Unlike a bare treatment history, the text directly connects prior treatment to an unsuccessful response.

**Evidence check:** This explicitly documents non-response to a named outpatient treatment and concurrent objective findings. It does not merely list a past prescription. The final fragment is incomplete, and JEV did not save a reason connecting these facts to its decision.

**Candidate verifier check:** Use as a positive control for evidence-backed non-response extraction; do not infer duration or adequacy of the course beyond what is supplied.

<a id="case-72232"></a>
### 72232: Persistent dehydration despite emergency treatment

**JEV:** Overturned (selected probability 0.920); **recorded outcome:** Overturned — **correct**. DistilBERT: Overturned (0.6909, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 704](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L704).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The child remained febrile and fatigued despite several IV fluid boluses of normal saline.

> The decision was made to admit him to the hospital to treat dehydration with IV fluids, and influenza with Tamiflu.

**Our reconstructed explanation (inference):** Persistent fever and fatigue despite repeated ED fluid boluses plausibly indicate that initial treatment did not settle the acute problem. This supports an escalation narrative without inventing a failed outpatient course.

**Evidence check:** Persistent symptoms after several emergency-department interventions are explicit. This is ED non-response, not proof of a failed outpatient regimen.

**Candidate verifier check:** Require the verifier to preserve treatment setting, sequence and response; avoid changing ED treatment into outpatient treatment.

<a id="case-72469"></a>
### 72469: Trauma with hypotension and falling hemoglobin

**JEV:** Overturned (selected probability 0.900); **recorded outcome:** Overturned — **correct**. DistilBERT: Overturned (0.7852, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 321](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L321).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The patient was transferred to a step down after hypotension and a hemoglobin (hgb) drop.

> The hypotension was to the 70's and 80's systolic.

> Ultimately the patient's hemoglobin dropped from 12.5 to 7.5 and she received 2 units of Packed red blood cells (PRBCs).

**Our reconstructed explanation (inference):** The drop in blood pressure and hemoglobin, transfusion, and transfer to higher monitoring plausibly dominate the nonoperative fracture plan. The useful distinction is that no surgery does not imply no acute monitoring need.

**Evidence check:** An objective change and escalation are documented despite a nonoperative fracture plan. Nonoperative does not mean no acute inpatient needs.

**Candidate verifier check:** Check temporal deterioration and non-surgical indications for monitoring; do not use no surgery as an automatic rejection signal.

<a id="case-72490"></a>
### 72490: Colitis with improvement and oral transition

**JEV:** Upheld (selected probability 0.960); **recorded outcome:** Upheld — **correct**. DistilBERT: Upheld (0.6923, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 1001](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L1001).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> She was hemodynamically stable and afebrile.

> She had completed a course of antibiotics a month prior.

> Her diarrhea and abdominal pain resolved, her diet was advanced, and she was switched to oral steroids and her home medications.

**Our reconstructed explanation (inference):** Stable examination, symptom resolution, diet advancement and transition to oral treatment plausibly favor lower-intensity management. That fits the label but could also reflect successful inpatient treatment, so the chronology matters before generalizing the reasoning.

**Evidence check:** Recovery and oral transition are documented. A completed antibiotic course a month earlier does not by itself demonstrate failure. Recovery occurred during treatment, so timing still matters.

**Candidate verifier check:** Distinguish completed from failed treatment, and discharge readiness from initial admission necessity.

<a id="case-72806"></a>
### 72806: Bleeding with worsening stability; correct Overturned

**JEV:** Overturned (selected probability 0.950); **recorded outcome:** Overturned — **correct**. DistilBERT: Overturned (0.6872, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 109](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L109).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> Her hemoglobin was 4.4 and hematocrit was 14.7.

> Gynecology was consulted, and the patient had large amounts of vaginal bleeding during the evaluation and became less stable.

> She was given Tranexamic acid and Provera emergently.

**Our reconstructed explanation (inference):** Severe anemia together with active large-volume bleeding, becoming less stable during evaluation and emergency medication plausibly supports admission. The trajectory adds context beyond the same hemoglobin value seen in the erroneous call 71646.

**Evidence check:** This records a trajectory of active bleeding and reduced stability, in addition to the severe lab value. It is a useful contrast to 71646, not proof that those particular differences caused the recorded outcomes.

**Candidate verifier check:** Extract active deterioration and its timing as separate evidence; a hemoglobin-only rule cannot distinguish this pair.

<a id="case-72849"></a>
### 72849: Heart failure context with reduced responsiveness

**JEV:** Overturned (selected probability 0.920); **recorded outcome:** Overturned — **correct**. DistilBERT: Overturned (0.8076, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 468](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L468).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The patient was lethargic and responsive to pain.

> Serum blood testing revealed an elevated Brain natriuretic peptide (BNP) level, elevated creatinine and an elevated troponin level.

> Echocardiogram revealed a dilated right ventricle and normal left ventricular ejection fraction (65% percent).

**Our reconstructed explanation (inference):** Reduced responsiveness, abnormal cardiac/renal markers and documented ventricular dysfunction plausibly outweighed the stable listed vital signs. The useful logic is to assess multiple dimensions of acuity rather than using normal pulse/BP as a complete stability test.

**Evidence check:** The text contains altered responsiveness and objective abnormalities despite stable listed vital signs. It describes systolic heart failure alongside a normal left ventricular ejection fraction and right-sided findings; preserve that complexity rather than inventing a uniformly reduced ejection fraction.

**Candidate verifier check:** Check for contradictory or differently scoped observations; do not let stable vital signs erase other acute findings.

<a id="case-72864"></a>
### 72864: Shoulder injuries with conservative plan

**JEV:** Upheld (selected probability 0.970); **recorded outcome:** Upheld — **correct**. DistilBERT: Overturned (0.5042, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 358](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L358).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The patient was provided a sling for immobilization and no further orthopedic intervention was recommended.

> The patient was deemed stable for discharge.

**Our reconstructed explanation (inference):** A sling, no further orthopedic intervention, functional assessment and explicit discharge stability plausibly suggest care that can continue outside the hospital. Unlike the trauma case 72469, this summary does not document hemorrhagic deterioration.

**Evidence check:** A conservative management plan and explicit discharge stability are supplied. This correctly predicted Upheld case contrasts with 72469, where fractures were also nonoperative but bleeding and hypotension were documented.

**Candidate verifier check:** Require absence of a documented competing acute need before interpreting conservative management as support for lower intensity.

<a id="case-72977"></a>
### 72977: Transient weakness with recovery of ambulation

**JEV:** Upheld (selected probability 0.960); **recorded outcome:** Upheld — **correct**. DistilBERT: Upheld (0.5866, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 593](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L593).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The patient was treated with intravenous (IV) fluids and felt much better the following day and could ambulate without assistance.

> The patient was then discharged to home with outpatient follow up arranged.

**Our reconstructed explanation (inference):** Rapid symptomatic improvement and independent ambulation after fluids plausibly support discharge with outpatient follow-up. The limited summary leaves the initial admission risk uncertain even though this decision matches the label.

**Evidence check:** The summary documents response and restored function. It is short and supplies little about the initial risk assessment; the correct label does not fill that gap.

**Candidate verifier check:** Extract the functional response but retain uncertainty about the original need and requested time window.

<a id="case-73017"></a>
### 73017: Syncope concern with normal emergency evaluation

**JEV:** Upheld (selected probability 0.890); **recorded outcome:** Upheld — **correct**. DistilBERT: Upheld (0.8217, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 353](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L353).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> In the ER, VS (vital signs) were normal, cardiac/lungs and neurological exam were all normal.

> The patient was stable with no further episodes of syncope.

**Our reconstructed explanation (inference):** Normal ED examinations, recovered glucose and no further syncope plausibly make the episode appear resolved rather than an ongoing inpatient problem. This is stronger than assuming normal findings simply because abnormalities are omitted.

**Evidence check:** Normal findings and no recurrence are explicitly stated, unlike merely unmentioned instability. The patient also has advanced renal disease; a verifier should keep relevant comorbid context.

**Candidate verifier check:** Distinguish explicit negative findings from missing findings; ensure the rationale addresses documented alternative risks.

<a id="case-73098"></a>
### 73098: Ongoing residential stay; history of treatment is not documented failure

**JEV:** Overturned (selected probability 0.920); **recorded outcome:** Upheld — **error**. DistilBERT: Overturned (0.5292, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 1000](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L1000).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The health plan denied the ongoing residential mental health stay.

> The patient has a history of outpatient and partial hospital program (PHP) mental health treatment with therapy and medication, and counseling for the substance use disorders.

> She was self-harming (cutting) and had expressed suicidal ideation with plans for an overdose or hanging self.

**Our reconstructed explanation (inference):** Serious self-harm/suicidality plus a history of outpatient/PHP care plausibly led to a story of lower-level treatment failing and residential care being necessary. That story overreaches the supplied history: response is not documented, and the denial concerns an ongoing stay rather than clearly the initial crisis.

**Evidence check:** Treatment history and serious symptoms are supplied. No sentence in this saved summary states that outpatient/PHP treatment failed, describes its response or adequacy, or locates those symptoms within the denied ongoing-stay dates. The summary ends mid-sentence.

**Candidate verifier check:** Require an explicit response span before calling treatment failed; distinguish initial admission from continued-stay need and mark missing date-specific evidence unresolved.

<a id="case-73459"></a>
### 73459: Readmission with persistent heart failure findings

**JEV:** Overturned (selected probability 0.880); **recorded outcome:** Overturned — **correct**. DistilBERT: Overturned (0.8933, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 760](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L760).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> He had recently been hospitalized with a congestive heart failure (CHF) exacerbation and was discharged the day prior to this admission.

> He was felt to have been prematurely discharged, and required additional diuresis.

**Our reconstructed explanation (inference):** Readmission the day after discharge, persistent CHF findings and a stated need for further diuresis plausibly indicate that the prior episode had not resolved. The reasoning is incomplete recovery after hospital care, not documented failure of outpatient medication.

**Evidence check:** The summary explicitly describes incomplete recovery after discharge and further treatment need. This is a readmission/course issue, not automatically failed outpatient treatment; the phrasing includes a reviewer-style judgment.

**Candidate verifier check:** Separate documented readmission and treatment needs from the assertion prematurely discharged; classify the setting correctly.

<a id="case-73483"></a>
### 73483: Severe comorbidity and incomplete acute course; wrong Overturned

**JEV:** Overturned (selected probability 0.950); **recorded outcome:** Upheld — **error**. DistilBERT: Upheld (0.7942, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 1007](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L1007).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> The patient is a female with medical history of alcohol use disorder, opiate use disorder, methadone, decompensated alcoholic cirrhosis, and portal hypertension; she was on palliative care.

> Her last paracentesis was several months prior.

> Physical examination was notable for jaundice, dyspnea, soft and nontender but distended and protuberant abdomen, and pedal edema.

**Our reconstructed explanation (inference):** Severe cirrhosis, prior infections, dyspnea, tachycardia and abnormal labs plausibly pushed the model toward Overturned. A possible error is allowing a high-risk background to stand in for a complete explanation of this admission's required intensity; the saved summary cuts off before that course is clear.

**Evidence check:** The summary supplies serious disease and current symptoms, but stops in the lab list before a complete treatment/course account. Prior admissions and paracentesis history do not establish failed outpatient management of this episode.

**Candidate verifier check:** Flag incomplete course/setting evidence and distinguish chronic severity from explicit evidence for the disputed admission.

<a id="case-73674"></a>
### 73674: Stable newborn with a stated monitoring plan; wrong Upheld

**JEV:** Upheld (selected probability 0.950); **recorded outcome:** Overturned — **error**. DistilBERT: Upheld (0.8571, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 686](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L686).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> Initially, she was in well newborn, rooming in with her mother, in an open crib, and tolerating feedings with normal voiding and stooling.

> The Hematologist recommended daily platelet counts while hospitalized with >50,000 as adequate for discharge.

**Our reconstructed explanation (inference):** Feeding normally, no bleeding and platelet counts above the stated discharge threshold plausibly led to Upheld. The potential omission is the hematologist's daily monitoring recommendation and the time period being evaluated, neither resolved by a single reassuring snapshot.

**Evidence check:** Initial stability coexists with a specialist monitoring recommendation. The passage does not fully resolve the discharge timing or coverage of the requested stay. A discharge threshold must not erase the monitoring question.

**Candidate verifier check:** Preserve monitoring rationale and chronology; mark an unsupported leap from stable now to no inpatient need as unresolved.

<a id="case-73792"></a>
### 73792: Chest pain with rising biomarkers and pulmonary findings

**JEV:** Overturned (selected probability 0.970); **recorded outcome:** Overturned — **correct**. DistilBERT: Overturned (0.5495, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 914](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L914).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> His brain natriuretic peptide (BNP) was elevated at 4,833, and troponin rose from 62.31 to 116.50.

> He had followed with a cardiologist in the past but stopped going because he felt the "blood pressure medications" he was being prescribed were unnecessary.

**Our reconstructed explanation (inference):** Rising troponin, pulmonary edema, dyspnea and heart failure findings plausibly support an acute inpatient episode despite the patient's later departure against advice. Prior stopped medication should be treated as nonadherence, not proof that the regimen failed.

**Evidence check:** The summary gives an acute marker trajectory. Prior cessation of follow-up is not documented pharmacologic treatment failure; leaving against advice does not establish lack of initial need.

**Candidate verifier check:** Keep nonadherence, treatment failure and acute deterioration as different categories.

<a id="case-73820"></a>
### 73820: Respiratory distress with oxygen support escalation

**JEV:** Overturned (selected probability 0.990); **recorded outcome:** Overturned — **correct**. DistilBERT: Overturned (0.6629, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 667](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L667).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> His vitals included pulse 176, respiratory rate 34, and oxygen saturation was in the 80's

> Bilevel positive airway pressure (BiPAP) was increased secondary to retractions

**Our reconstructed explanation (inference):** Low oxygen saturation, respiratory distress and increased BiPAP provide a direct acute-support narrative for Overturned. Later weaning to room air describes recovery, not an absence of the earlier need.

**Evidence check:** Observed oxygenation and escalation of respiratory support are explicit. Subsequent weaning and discharge belong to a later stage of the course.

**Candidate verifier check:** Link support escalation to the acute phase; do not negate the earlier evidence with later recovery.

<a id="case-73870"></a>
### 73870: Resolved tremor without ongoing complaint

**JEV:** Upheld (selected probability 1.000); **recorded outcome:** Upheld — **correct**. DistilBERT: Upheld (0.7917, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line 563](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L563).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

> By the time patient reached ED tremors had resolved.

> The patient was hemodynamically stable. In fact, the patient was without complaint once the tremors had resolved.

**Our reconstructed explanation (inference):** Symptoms had already resolved before ED assessment, with explicit hemodynamic stability and no remaining complaint. This makes the lower-intensity interpretation more direct than cases where stability appeared only after treatment or monitoring.

**Evidence check:** Resolution before emergency evaluation and explicit stability are supplied. The same certainty score of 1.0 also occurs in the wrong call 71897, so certainty alone does not separate them.

**Candidate verifier check:** Use explicit timing of resolution and remaining needs; do not treat a score of 1.0 as independent corroboration.


## Sources and reproducibility

- [Canonical saved routing decisions](../../../../distilbert/selective-automation/pass13/evaluation_decisions.csv), joined by `row_id`.
- [Saved JEV outputs](../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl), with JSONL line links in each case.
- [Frozen prompt](../../../../distilbert/selective-automation/pass13/jev_prompt.json) and [rule](../../../../distilbert/selective-automation/pass13/rule.json).
- Local input manifest: `jev/full-test-focused/jev_sample.json`, using only `sample[].text` and the recorded decision. This large local source may not be included in a Git checkout. Each quoted passage is checked as an exact substring of its row's input text. Source hashes are in [audit_verification.json](audit_verification.json).
- [build_audit.py](build_audit.py) contains the manually authored case annotations and reconstructs the README from [README.template.md](README.template.md). It checks the cohort, labels, thresholds, absence of saved reasons, quote substrings, baseline counts and harmful override. The manual explanations are hypothesis generation, not blinded annotation or model-provided rationale.

From the repository root:

```bash
python3 'jev/selective-automation/best run/additional-coverage-audit/build_audit.py'
```

No model is trained or called by this command. It reproduces the audit from saved artifacts; it does not validate xverifier or establish a causal explanation for any historical outcome.
