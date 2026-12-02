"""Offline reconstruction and quote validation for the 26 marginal acceptances."""
import csv,hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
SOURCE=ROOT/'distilbert/selective-automation/pass13'

def note(title,quotes,observation,test):return dict(title=title,quotes=quotes,observation=observation,test=test)
NOTES={
71217:note('Buttock abscess; later stability versus pre-admission deterioration',[
'The patient remained afebrile, hemodynamically stable and clinically improved.',
'According to the documentation, the patient presented with worsening left buttock abscess despite treatment by his primary care provider with a course of oral antibiotics.'
], 'The summary explicitly documents worsening despite an outpatient antibiotic course. It also describes stability after drainage and intravenous antibiotics. Treating later improvement as proof that admission was unnecessary would ignore chronology; whether JEV did so is unknown.','Separate pre-admission non-response from post-treatment recovery; extract both rather than allowing a stability-only justification.'),
71402:note('Gastroenteritis; resolved findings and tolerated intake',[
'The child was given an oral challenge of breast milk that he tolerated well.',
'A second abdominal sonogram was performed showed resolution of the aforementioned target lesion.',
'He remained hemodynamically stable and vomiting and diarrhea never recurred.'
], 'There are explicit recovery observations, including an oral challenge and repeat imaging, not merely an absence of listed symptoms. The summary also says he was admitted for hydration and observation and ends mid-word; the recorded Upheld label does not establish that every observation belongs to the admission decision point.','Check when resolution was documented and preserve the initial imaging concern; do not generalize all recovery to lack of initial need.'),
71628:note('Atrial fibrillation; conversion and later stability',[
'It was reported that while being evaluated by Cardiology her rhythm spontaneously converted to sinus tachycardia; she was admitted to the telemetry unit.',
'A repeat EKG was done that revealed atrial fibrillation.',
'After a period of medical stability, the patient was discharged home.'
], 'This correctly predicted Upheld case contains both improvement and recurrent atrial fibrillation. A selective quotation of conversion alone would omit contrary evidence.','Extract recurrence and observation timing alongside improvement; distinguish temporary response from sustained resolution.'),
71637:note('Syncope with documented conduction abnormality',[
'The patient had episodes of second-degree atrioventricular (AV) block with dizziness, pre-syncope, and syncope, which was not readily reversible and required permanent pacemaker implantation.',
'The patient met criteria for inpatient admission.'
], 'The summary connects an identified abnormality to symptoms and an intervention. It also contains reviewer-style language explicitly asserting admission criteria, which may simplify historical prediction but is not necessarily available at intake.','Require concrete clinical evidence behind a necessity assertion; flag reviewer-style conclusions separately from primary observations.'),
71646:note('Severe anemia and transfusion; wrong Overturned',[
'This is a female who was sent to the emergency room by Hematology due to a hemoglobin of 4.4.',
'The patient was admitted and treated with intravenous one liter normal saline (NS) bolus, pantoprazole 80 milligrams (mg) intravenously, and four units of packed red blood cells (pRBCs).'
], 'The severe measurement and treatment are real in the input, yet the recorded outcome is Upheld. The summary does not explain the adjudication boundary between inpatient and another setting. This is not evidence that the lab value was fabricated or that the label is wrong.','Do not equate serious disease or treatment delivered with proof of the requested setting. Ask whether the summary actually establishes that setting and the contested period.'),
71733:note('Asthma with documented poor response; wrong Overturned',[
'one-day history of increasing wheezing poorly responsive to albuterol treatments.',
'He continued to exhibit significant distress with retractions and poor air movement.',
'The patient was admitted for ongoing management of acute on chronic asthma exacerbation with albuterol every two hours.'
], 'Unlike a mere treatment history, this text explicitly records poor response and persistent distress. JEV still disagrees with the Upheld outcome. The input ends mid-list, so the later course and precise disputed period are incomplete.','A non-response extractor must mark this as documented; it must not relabel real evidence as unsupported just because the prediction was wrong. Test a separate completeness/setting-necessity check.'),
71776:note('Metabolic derangement with anemia',[
'The patient was in diabetic ketoacidosis (DKA) versus hyperosmolar syndrome with a blood sugar (BS) of 541.',
'The patient was given intravenous (IV) fluids, insulin and 2 units of packed red blood cells (PRBCs).'
], 'Concrete biochemical abnormalities and corrective treatments are supplied. The summary initially includes a differential diagnosis and ends mid-sentence; these uncertainties should remain visible even though the prediction matches the outcome.','Keep observed values separate from definitive diagnosis and distinguish treatments received from proof of required setting.'),
71897:note('Postoperative pediatric airway monitoring; wrong Upheld',[
'In the ER the patient was in stable condition.',
'She was admitted to the medical surgical unit for pulse oximetry monitoring.',
'She presented to the emergency room (ER) with complaints of shortness of breath (SOB) after trying an advancing diet.'
], 'The text includes stability and normal postoperative findings, but also recent airway repair, dyspnea associated with diet advancement, and an explicit monitoring purpose. Whether monitoring required admission is not resolved by the word stable.','Check whether the proposed rationale addresses the stated monitoring need and postoperative context instead of treating stable as dispositive.'),
72137:note('Back pain, prior treatment attempts and surgery; wrong Overturned',[
'He had a history of chronic low back pain, for which he had seen a pain management specialist and had an epidural a few months prior. He had tried Advil.',
'The patient was taken to surgery for L4-5 (fourth lumbar spine vertebra-fifth lumbar spine vertebra) discectomy.'
], 'An epidural and Advil are documented as attempted. Their response, adequacy and relevance to the current episode are not stated. Surgery occurred, but that alone does not explain the disputed inpatient status.','Reject a proposed failed-outpatient-treatment claim based solely on had an epidural or tried Advil; separately verify the requested setting rather than only the procedure.'),
72213:note('Stroke with an imaging finding and monitoring plan',[
'Magnetic resonance imaging (MRI) of the brain was done and showed acute punctate infarct of the posterior limb of the left internal capsule.',
'She was admitted for stroke management that includes frequent neurologic checks and telemetry.'
], 'The summary supplies an acute imaging finding and a specific management plan, rather than only a rule-out concern. It ends with an incomplete final phrase.','Check whether a positive finding and monitoring plan are explicitly linked to the requested care; do not invent the missing conclusion.'),
72215:note('Facial cellulitis with explicit outpatient non-response',[
'He presented to the emergency room with a recurrence of a left nostril abscess and facial cellulitis after non-response to outpatient treatment with amoxicillin.',
'Inflammatory markers C-Reactive Protein (72) and WBC (white blood cells) (17.9) were markedly elevated.'
], 'This explicitly documents non-response to a named outpatient treatment and concurrent objective findings. It does not merely list a past prescription. The final fragment is incomplete, and JEV did not save a reason connecting these facts to its decision.','Use as a positive control for evidence-backed non-response extraction; do not infer duration or adequacy of the course beyond what is supplied.'),
72232:note('Persistent dehydration despite emergency treatment',[
'The child remained febrile and fatigued despite several IV fluid boluses of normal saline.',
'The decision was made to admit him to the hospital to treat dehydration with IV fluids, and influenza with Tamiflu.'
], 'Persistent symptoms after several emergency-department interventions are explicit. This is ED non-response, not proof of a failed outpatient regimen.','Require the verifier to preserve treatment setting, sequence and response; avoid changing ED treatment into outpatient treatment.'),
72469:note('Trauma with hypotension and falling hemoglobin',[
'The patient was transferred to a step down after hypotension and a hemoglobin (hgb) drop.',
"The hypotension was to the 70's and 80's systolic.",
"Ultimately the patient's hemoglobin dropped from 12.5 to 7.5 and she received 2 units of Packed red blood cells (PRBCs)."
], 'An objective change and escalation are documented despite a nonoperative fracture plan. Nonoperative does not mean no acute inpatient needs.','Check temporal deterioration and non-surgical indications for monitoring; do not use no surgery as an automatic rejection signal.'),
72490:note('Colitis with improvement and oral transition',[
'She was hemodynamically stable and afebrile.',
'She had completed a course of antibiotics a month prior.',
'Her diarrhea and abdominal pain resolved, her diet was advanced, and she was switched to oral steroids and her home medications.'
], 'Recovery and oral transition are documented. A completed antibiotic course a month earlier does not by itself demonstrate failure. Recovery occurred during treatment, so timing still matters.','Distinguish completed from failed treatment, and discharge readiness from initial admission necessity.'),
72806:note('Bleeding with worsening stability; correct Overturned',[
'Her hemoglobin was 4.4 and hematocrit was 14.7.',
'Gynecology was consulted, and the patient had large amounts of vaginal bleeding during the evaluation and became less stable.',
'She was given Tranexamic acid and Provera emergently.'
], 'This records a trajectory of active bleeding and reduced stability, in addition to the severe lab value. It is a useful contrast to 71646, not proof that those particular differences caused the recorded outcomes.','Extract active deterioration and its timing as separate evidence; a hemoglobin-only rule cannot distinguish this pair.'),
72849:note('Heart failure context with reduced responsiveness',[
'The patient was lethargic and responsive to pain.',
'Serum blood testing revealed an elevated Brain natriuretic peptide (BNP) level, elevated creatinine and an elevated troponin level.',
'Echocardiogram revealed a dilated right ventricle and normal left ventricular ejection fraction (65% percent).'
], 'The text contains altered responsiveness and objective abnormalities despite stable listed vital signs. It describes systolic heart failure alongside a normal left ventricular ejection fraction and right-sided findings; preserve that complexity rather than inventing a uniformly reduced ejection fraction.','Check for contradictory or differently scoped observations; do not let stable vital signs erase other acute findings.'),
72864:note('Shoulder injuries with conservative plan',[
'The patient was provided a sling for immobilization and no further orthopedic intervention was recommended.',
'The patient was deemed stable for discharge.'
], 'A conservative management plan and explicit discharge stability are supplied. This correctly predicted Upheld case contrasts with 72469, where fractures were also nonoperative but bleeding and hypotension were documented.','Require absence of a documented competing acute need before interpreting conservative management as support for lower intensity.'),
72977:note('Transient weakness with recovery of ambulation',[
'The patient was treated with intravenous (IV) fluids and felt much better the following day and could ambulate without assistance.',
'The patient was then discharged to home with outpatient follow up arranged.'
], 'The summary documents response and restored function. It is short and supplies little about the initial risk assessment; the correct label does not fill that gap.','Extract the functional response but retain uncertainty about the original need and requested time window.'),
73017:note('Syncope concern with normal emergency evaluation',[
'In the ER, VS (vital signs) were normal, cardiac/lungs and neurological exam were all normal.',
'The patient was stable with no further episodes of syncope.'
], 'Normal findings and no recurrence are explicitly stated, unlike merely unmentioned instability. The patient also has advanced renal disease; a verifier should keep relevant comorbid context.','Distinguish explicit negative findings from missing findings; ensure the rationale addresses documented alternative risks.'),
73098:note('Ongoing residential stay; history of treatment is not documented failure',[
'The health plan denied the ongoing residential mental health stay.',
'The patient has a history of outpatient and partial hospital program (PHP) mental health treatment with therapy and medication, and counseling for the substance use disorders.',
'She was self-harming (cutting) and had expressed suicidal ideation with plans for an overdose or hanging self.'
], 'Treatment history and serious symptoms are supplied. No sentence in this saved summary states that outpatient/PHP treatment failed, describes its response or adequacy, or locates those symptoms within the denied ongoing-stay dates. The summary ends mid-sentence.','Require an explicit response span before calling treatment failed; distinguish initial admission from continued-stay need and mark missing date-specific evidence unresolved.'),
73459:note('Readmission with persistent heart failure findings',[
'He had recently been hospitalized with a congestive heart failure (CHF) exacerbation and was discharged the day prior to this admission.',
'He was felt to have been prematurely discharged, and required additional diuresis.'
], 'The summary explicitly describes incomplete recovery after discharge and further treatment need. This is a readmission/course issue, not automatically failed outpatient treatment; the phrasing includes a reviewer-style judgment.','Separate documented readmission and treatment needs from the assertion prematurely discharged; classify the setting correctly.'),
73483:note('Severe comorbidity and incomplete acute course; wrong Overturned',[
'The patient is a female with medical history of alcohol use disorder, opiate use disorder, methadone, decompensated alcoholic cirrhosis, and portal hypertension; she was on palliative care.',
'Her last paracentesis was several months prior.',
'Physical examination was notable for jaundice, dyspnea, soft and nontender but distended and protuberant abdomen, and pedal edema.'
], 'The summary supplies serious disease and current symptoms, but stops in the lab list before a complete treatment/course account. Prior admissions and paracentesis history do not establish failed outpatient management of this episode.','Flag incomplete course/setting evidence and distinguish chronic severity from explicit evidence for the disputed admission.'),
73674:note('Stable newborn with a stated monitoring plan; wrong Upheld',[
'Initially, she was in well newborn, rooming in with her mother, in an open crib, and tolerating feedings with normal voiding and stooling.',
'The Hematologist recommended daily platelet counts while hospitalized with >50,000 as adequate for discharge.'
], 'Initial stability coexists with a specialist monitoring recommendation. The passage does not fully resolve the discharge timing or coverage of the requested stay. A discharge threshold must not erase the monitoring question.','Preserve monitoring rationale and chronology; mark an unsupported leap from stable now to no inpatient need as unresolved.'),
73792:note('Chest pain with rising biomarkers and pulmonary findings',[
'His brain natriuretic peptide (BNP) was elevated at 4,833, and troponin rose from 62.31 to 116.50.',
'He had followed with a cardiologist in the past but stopped going because he felt the "blood pressure medications" he was being prescribed were unnecessary.'
], 'The summary gives an acute marker trajectory. Prior cessation of follow-up is not documented pharmacologic treatment failure; leaving against advice does not establish lack of initial need.','Keep nonadherence, treatment failure and acute deterioration as different categories.'),
73820:note('Respiratory distress with oxygen support escalation',[
"His vitals included pulse 176, respiratory rate 34, and oxygen saturation was in the 80's",
'Bilevel positive airway pressure (BiPAP) was increased secondary to retractions'
], 'Observed oxygenation and escalation of respiratory support are explicit. Subsequent weaning and discharge belong to a later stage of the course.','Link support escalation to the acute phase; do not negate the earlier evidence with later recovery.'),
73870:note('Resolved tremor without ongoing complaint',[
'By the time patient reached ED tremors had resolved.',
'The patient was hemodynamically stable. In fact, the patient was without complaint once the tremors had resolved.'
], 'Resolution before emergency evaluation and explicit stability are supplied. The same certainty score of 1.0 also occurs in the wrong call 71897, so certainty alone does not separate them.','Use explicit timing of resolution and remaining needs; do not treat a score of 1.0 as independent corroboration.')
}

HYPOTHESES = {
71217: "JEV may have treated the eventual stability, lack of further surgery and oral discharge plan as signs that inpatient care was unnecessary. That reading gives too little weight to worsening despite oral antibiotics before admission and improvement after inpatient treatment.",
71402: "A plausible Upheld rationale is that the suspected obstruction resolved on repeat imaging, oral intake was tolerated, and symptoms did not recur. These concrete findings can make the requested intensive setting look unnecessary, though the original observation rationale still needs attention.",
71628: "The model may have read conversion after treatment and eventual stability as a short-lived rhythm problem manageable at lower intensity. That aligns with the label here, but recurrence on the repeat EKG means it is not a clean resolution-only example.",
71637: "Recurrent symptomatic conduction block, a stated lack of ready reversibility, and permanent pacemaker implantation give a coherent reason to favor the inpatient request. The explicit admission-criteria assertion may also make this historical summary unusually easy.",
71646: "A likely Overturned rationale is that hemoglobin 4.4, symptoms, possible gastrointestinal bleeding and four units of blood sound too serious for lower-intensity care. The possible mistake is substituting disease severity and treatment volume for proof of the disputed inpatient status; the summary does not establish why the recorded outcome differs.",
71733: "Persistent respiratory distress after bronchodilators and a need for frequent further treatment plausibly drove Overturned. This is not a mere attempted-treatment mistake: non-response is explicit. The unresolved issue is whether those facts justify the specific admission or period under review, especially with an incomplete course.",
71776: "The combination of marked hyperglycemia, metabolic disturbance and severe anemia plausibly suggests a need for closely managed correction rather than simple discharge. That interpretation agrees with the outcome, although the setting requirement is not independently proven by this audit.",
71897: "Stable examination, normal postoperative scope, tolerating diet and outpatient speech follow-up plausibly led to Upheld. The potential blind spot is preventive airway monitoring after recent surgery: a patient can appear stable while the reason for monitoring remains relevant.",
72137: "Neurologic weakness, impaired walking, disc herniation and subsequent surgery plausibly made Overturned attractive. A second possible shortcut is converting prior epidural/Advil use into failed conservative care. The latter is unsupported because the response to those treatments is not stated.",
72213: "An MRI-confirmed acute infarct plus frequent neurologic checks and telemetry supplies a concrete link between an acute finding and the requested management. That is a stronger rationale than symptoms of possible stroke alone.",
72215: "The most defensible reconstructed rationale is recurrence after explicitly documented non-response to amoxicillin, accompanied by elevated inflammatory markers. Unlike a bare treatment history, the text directly connects prior treatment to an unsuccessful response.",
72232: "Persistent fever and fatigue despite repeated ED fluid boluses plausibly indicate that initial treatment did not settle the acute problem. This supports an escalation narrative without inventing a failed outpatient course.",
72469: "The drop in blood pressure and hemoglobin, transfusion, and transfer to higher monitoring plausibly dominate the nonoperative fracture plan. The useful distinction is that no surgery does not imply no acute monitoring need.",
72490: "Stable examination, symptom resolution, diet advancement and transition to oral treatment plausibly favor lower-intensity management. That fits the label but could also reflect successful inpatient treatment, so the chronology matters before generalizing the reasoning.",
72806: "Severe anemia together with active large-volume bleeding, becoming less stable during evaluation and emergency medication plausibly supports admission. The trajectory adds context beyond the same hemoglobin value seen in the erroneous call 71646.",
72849: "Reduced responsiveness, abnormal cardiac/renal markers and documented ventricular dysfunction plausibly outweighed the stable listed vital signs. The useful logic is to assess multiple dimensions of acuity rather than using normal pulse/BP as a complete stability test.",
72864: "A sling, no further orthopedic intervention, functional assessment and explicit discharge stability plausibly suggest care that can continue outside the hospital. Unlike the trauma case 72469, this summary does not document hemorrhagic deterioration.",
72977: "Rapid symptomatic improvement and independent ambulation after fluids plausibly support discharge with outpatient follow-up. The limited summary leaves the initial admission risk uncertain even though this decision matches the label.",
73017: "Normal ED examinations, recovered glucose and no further syncope plausibly make the episode appear resolved rather than an ongoing inpatient problem. This is stronger than assuming normal findings simply because abnormalities are omitted.",
73098: "Serious self-harm/suicidality plus a history of outpatient/PHP care plausibly led to a story of lower-level treatment failing and residential care being necessary. That story overreaches the supplied history: response is not documented, and the denial concerns an ongoing stay rather than clearly the initial crisis.",
73459: "Readmission the day after discharge, persistent CHF findings and a stated need for further diuresis plausibly indicate that the prior episode had not resolved. The reasoning is incomplete recovery after hospital care, not documented failure of outpatient medication.",
73483: "Severe cirrhosis, prior infections, dyspnea, tachycardia and abnormal labs plausibly pushed the model toward Overturned. A possible error is allowing a high-risk background to stand in for a complete explanation of this admission's required intensity; the saved summary cuts off before that course is clear.",
73674: "Feeding normally, no bleeding and platelet counts above the stated discharge threshold plausibly led to Upheld. The potential omission is the hematologist's daily monitoring recommendation and the time period being evaluated, neither resolved by a single reassuring snapshot.",
73792: "Rising troponin, pulmonary edema, dyspnea and heart failure findings plausibly support an acute inpatient episode despite the patient's later departure against advice. Prior stopped medication should be treated as nonadherence, not proof that the regimen failed.",
73820: "Low oxygen saturation, respiratory distress and increased BiPAP provide a direct acute-support narrative for Overturned. Later weaning to room air describes recovery, not an absence of the earlier need.",
73870: "Symptoms had already resolved before ED assessment, with explicit hemodynamic stability and no remaining complaint. This makes the lower-intensity interpretation more direct than cases where stability appeared only after treatment or monitoring."
}

def main():
 decisions=list(csv.DictReader((SOURCE/'evaluation_decisions.csv').open()))
 samples=json.loads((ROOT/'jev/full-test-focused/jev_sample.json').read_text())['sample'];cases={r['row_id']:r for r in samples}
 saved={r['row_id']:(line,r) for line,r in enumerate(map(json.loads,(SOURCE/'jev_evaluation_predictions.jsonl').read_text().splitlines()),1)}
 cohort=[r for r in decisions if r['route']=='automate' and float(r['distilbert_probability'])<.9]
 assert len(cohort)==26 and sum(r['prediction']==r['true'] for r in cohort)==18
 assert {int(r['row_id']) for r in cohort}==set(NOTES)==set(HYPOTHESES)
 for r in cohort:
  i=int(r['row_id']);p=saved[i][1];assert cases[i]['decision']==r['true']==p['true']
  assert p['pred']==r['prediction'] and p['score']>=.875 and r['prediction_source']=='JEV specialist'
  assert set(p['answers']['assessment'])=={'choice','probabilities','confidence'}
  assert not any(key in p for key in ['reason','reasoning','explanation','rationale','evidence'])
  for q in NOTES[i]['quotes']:assert q in cases[i]['text'],(i,q)
 baseline=[r for r in decisions if float(r['distilbert_probability'])>=.9]
 assert len(baseline)==515 and sum(r['distilbert_prediction']==r['true'] for r in baseline)==485
 flips=[r for r in baseline if r['prediction']!=r['distilbert_prediction']];assert [r['row_id'] for r in flips]==['73267']
 # Match the best-run copy so the audit is tied to the user's latest report.
 assert (HERE.parent/'evaluation_decisions.csv').read_bytes()==(SOURCE/'evaluation_decisions.csv').read_bytes()
 table=[];details=[]
 for r in sorted(cohort,key=lambda r:int(r['row_id'])):
  i=int(r['row_id']);n=NOTES[i];good=r['prediction']==r['true'];line=saved[i][0]
  table.append(f"| [{i}](#case-{i}) | {r['prediction']} | {r['true']} | {'Correct' if good else 'Error'} | {float(r['jev_score']):.3f} | {r['distilbert_prediction']} / {float(r['distilbert_probability']):.4f} | Unknown |")
  quotes='\n\n'.join('> '+q for q in n['quotes'])
  details.append(f'''<a id="case-{i}"></a>
### {i}: {n['title']}

**JEV:** {r['prediction']} (selected probability {float(r['jev_score']):.3f}); **recorded outcome:** {r['true']} — **{'correct' if good else 'error'}**. DistilBERT: {r['distilbert_prediction']} ({float(r['distilbert_probability']):.4f}, below 0.90). Saved JEV basis: **unknown**; no reason or citation is stored. [Saved output, line {line}](../../../../../../distilbert/selective-automation/pass13/jev_evaluation_predictions.jsonl#L{line}).

**Verbatim input evidence selected by the auditor, not attributed to JEV:**

{quotes}

**Our reconstructed explanation (inference):** {HYPOTHESES[i]}

**Evidence check:** {n['observation']}

**Candidate verifier check:** {n['test']}
''')
 template=(HERE/'README.template.md').read_text()
 result=template.replace('{{CASE_TABLE}}','\n'.join(table)).replace('{{CASE_DETAILS}}','\n'.join(details))
 # This directory is four levels below repository root; source links use four ../ segments.
 result=result.replace('../../../../../../','../../../../')
 (HERE/'README.md').write_text(result)
 paths=[SOURCE/'evaluation_decisions.csv',SOURCE/'jev_evaluation_predictions.jsonl',SOURCE/'jev_prompt.json',ROOT/'jev/full-test-focused/jev_sample.json']
 manifest={'scope':'26 new acceptances beyond DistilBERT >=0.90','new_api_calls':0,'cohort_ids':sorted(NOTES),'accepted':26,'correct':18,'errors':8,'saved_reason_available':0,'verbatim_quote_substring_checks':sum(len(x['quotes']) for x in NOTES.values()),'sources':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
 (HERE/'audit_verification.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(json.dumps({k:v for k,v in manifest.items() if k not in ['sources','cohort_ids']},indent=2))
if __name__=='__main__':main()
