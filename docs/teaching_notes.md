# Teaching Notes: Who Survived the Titanic?

A presenter script for the generated `slides/titanic_slides.pdf` deck (47 content
slides plus references), written for a live classroom session. Audience: coders
with variable data science experience. Total time: about 60 minutes of
presentation (the slide budgets below sum to just under that) plus 5 to 10
minutes of questions. Each slide below lists its time
budget, the one message it must land, talking points, a question to ask the room,
and the misconception to watch for. Fast-moving slides share an entry.

## Learning objectives

By the end of the session, students can:

1. Name the CRISP-DM phases and place any data-science task within them.
2. Classify a new problem as classification, regression, or clustering by
   inspecting the target.
3. Write a data-generating-process (DGP) prior before charting, and use it to
   judge what the data can and cannot say.
4. Spot data leakage by inspecting null patterns, and explain why a leaky model's
   test score is worthless.
5. Build a naive baseline first and use it to judge whether a model learned
   anything real.
6. Read a confusion matrix and an odds ratio, and explain a model's behavior to a
   non-technical stakeholder.
7. Argue the trade-off between an explainable model and a black box with numbers,
   not slogans.
8. Explain why cross-validation splits must respect groups when rows are not
   independent.
9. State whether a test statistic actually backs an EDA claim, and distinguish
   association from causation.
10. Translate model results into a business recommendation with explicit cost,
    explainability, and validation trade-offs.

## Slide-by-slide script

### Slide 1: Title (30 s)

**Key message**: this is a story about process, not about the Titanic.

Introduce yourself and frame the session: "We are going to predict who survived
the Titanic, but the real product is a method you can reuse on any problem."

### Slide 2: April 15, 1912 (1 min)

**Key message**: survival was not random, and that is what makes prediction possible.

- Let the numbers breathe: about 2,200 aboard, about 710 survived, about 1,500
  did not. Note the slide's caveat: historical totals vary by source; all
  modeling numbers come from the 1,309-row titanic3 dataset.
- **Ask the room**: "If survival were pure luck, could any model beat a weighted
  coin flip?" Wait for someone to say no - that is the point.
- **Misconception**: students often think prediction means foresight. Clarify
  that we are doing retrospective pattern learning on known outcomes.

### Slide 3: How Do Data Scientists Work? CRISP-DM (1.5 min)

**Key message**: agree on the process before touching any code.

- Walk the loop once: understand the question, understand the data, prepare it,
  model it, evaluate honestly, ship.
- Stress that evaluation usually sends you back to the start with better
  questions. Real projects are loops, not lines.
- **Ask the room**: "Which phase do you think eats the most hours in practice?"
  (Data preparation - most will guess modeling.)
- **Misconception**: data science is mostly model-fitting. The loop shows
  modeling is one box out of six.

### Slide 4: Greenfield vs Brownfield (1 min)

**Key message**: projects start differently depending on what already exists.

- Greenfield: no reliable data yet; the work is defining the question and
  collecting. Brownfield: data, prior work, and domain knowledge exist; the work
  is auditing what to reuse and what to reject.
- This project is brownfield: the dataset, the women-and-children-first history,
  and the known leakage traps all pre-exist. Our job is honest reuse.
- **Misconception**: reuse is free. The brownfield risk is copying prior work
  without checking leakage or fit.

### Slide 5: What Kind of Problem Is This? (1.5 min)

**Key message**: two questions identify any prediction problem - derive the type,
never assume it.

- Question one: do we have past examples with known outcomes? Yes, so this is
  supervised learning. Question two: is the answer a category or a quantity? A
  category (survived or not), so this is binary classification.
- Use the contrast box: same dataset, three different problems depending on the
  target you pick.
- **Ask the room**: "I want to predict how much a passenger paid. What problem
  type is that?" (Regression.)
- **Misconception**: "every prediction is regression because numbers come out."
  The output of a classifier is a category (or a probability of one).

### Slide 6: What We Know About Each Passenger (1.5 min)

**Key message**: read the full data dictionary before any code.

- Walk the table top to bottom quickly; the target is highlighted at the top.
- Point at the missingness column: it is not noise, it is information.
- Flag the two orange "suspicious" rows without explaining them: "boat is 62.9%
  missing, body 90.8% - and the pattern of who is missing looks too convenient.
  Hold that thought; we deal with them in feature engineering."
- **Misconception**: more columns always help. Some columns will turn out to be
  poison, not signal.

### Slide 7: How to Attack Any Classification Problem (1 min)

**Key message**: this six-step checklist is the talk's takeaway; CRISP-DM is the
map, this is our route.

- Read the six steps aloud; note the gray tags tie each step to a CRISP-DM phase.
- Tell students the rest of the talk walks the checklist in order; step 1 is
  what we just did on slide 5.

### Slide 8: DGP Prior: How Could Survival Be Generated? (1.5 min)

**Key message**: before any chart, write the story of how the rows and labels
could have been produced.

- Walk the four mechanisms: the evacuation norm (sex, age), access (class, deck),
  groups (families and tickets move together), and fare as a proxy for class.
- The small graph is a prior, not a conclusion: the next slides test each arrow.
- **Ask the room**: "Which arrow would you bet is weakest?" (Most pick fare -
  correct, and the data will agree.)
- **Misconception**: a prior biases the analysis. The opposite: an explicit prior
  is what makes the analysis falsifiable.

### Slide 9: EDA Is Hypothesis Generation (1.5 min)

**Key message**: good EDA writes down guesses the data can confirm or kill.

- Base rate first: only 38.2% survived. Every later number gets compared to this.
- Read the three hypotheses: H1 women and children first, H2 class shaped access,
  H3 traveling alone hurt. Each comes from the DGP prior, not from charts.
- **Ask the room**: "What would you add as H4?" (Common answers: port of
  embarkation, crew vs passenger.)
- **Misconception**: EDA means making plots until something looks interesting.
  Hypotheses come first; plots are the judges.

### Slide 10: The Base Rate, Visualised (30 s)

**Key message**: 61.8% died, 38.2% survived; the all-died model scores 61.8% and
learns nothing. Read it and move on - the accuracy trap returns at slide 29.

### Slide 11: Who Survived? (1.5 min)

**Key message**: the first two hypotheses survive contact with the data.

- H1 sex part confirmed: 72.7% of women survived versus 19.1% of men.
- H2 class part confirmed: first class 2.4 times more likely than third.
- **Ask the room**: "Given only these two charts, what one-line rule would you
  write as a predictor?" Someone will invent the gender rule - bank it for
  slide 31.

### Slide 12: Sex x Class: The Full Picture (1.5 min)

**Key message**: the interaction is the story, not the margins.

- Read the corners: first-class women 96.5%, third-class women 49.1%, men low
  everywhere (34.1%, 14.6%, 15.2%).
- Class cut a woman's survival in half; for men it barely mattered. That is an
  interaction, and it directly motivates the sex-by-class feature engineered
  later.
- **Misconception**: two strong main effects tell the whole story. Show how the
  female column collapses across classes.

### Slide 13: Age: Hidden Signal; Fare: Hidden Confounder (1.5 min)

**Key message**: charts suggest verdicts; only tests deliver them.

- H1 age part: the survivor curve bulges at childhood ages - but ask the room
  whether a visible bulge proves anything. Leave the question hanging.
- H2 fare part: higher fare correlates with survival, but fare mostly travels
  with class - the slide calls it a hidden confounder, and slide 44 will show
  the correlation collapse within classes.
- Be honest about H3: it looks weaker in raw counts, so we engineer a
  family-size feature and let the models weigh it. Not every hypothesis wins.
- Close with the slide's own line: eyes are not evidence; tests come next.

### Slide 14: How Features Move Together (45 s)

**Key message**: the correlation heatmap is Rung-1 association, nothing more.

- One number to point at: pclass and fare have r of about -0.56, overlapping but
  not identical signal, so we keep both.
- The heatmap cannot say which causes which - that framing pays off in the
  causal section.

### Slide 15: Are These Differences Real? (2 min)

**Key message**: match the test to the data type, check its assumptions, and let
the p-value deliver the verdict.

- Chi-squared for categoricals, valid because every expected cell count is at
  least 5. Mann-Whitney U for the skewed numerics - the t-test assumes normality
  and fare has skew above 3.5.
- Seven tests means seven chances at a fluke: Benjamini-Hochberg keeps the
  false-discovery rate at bay.
- The verdicts: sex, class, and fare are overwhelming (p around 1e-81, 1e-28,
  1e-26). Only raw **age fails (p = 0.18)** even though the children's bump is
  real: the signal drowns in the adult majority. This is the slide's punchline -
  a chart can look convincing while the test says no.
- **Ask the room**: "The age chart looked convincing. The test says no. Which
  do you trust, and what do you do next?" (Answer: dig for the subgroup -
  which is exactly the title feature.)
- **Misconception**: "a significant p-value means a big effect." Significance
  is about evidence, not size; with 1,309 rows even small effects can clear it.

### Slides 16-17: So, Who Was More Likely to Live? / EDA Can Keep Going (1 min)

**Key message**: EDA already answers the headline question descriptively; the
fare table is a preview of confounding.

- Read the answer: women, higher classes, children. Then point at the
  fare-within-class table: +0.24 overall shrinks to almost nothing inside each
  class. Say "remember this table" - it returns in the causal section.
- Slide 17 is a half-beat: more EDA is always possible; the goal is understanding
  the data-generating process, not more charts.

### Slide 18: Real Data Is Never Clean (1.5 min)

**Key message**: every fill is a modeling decision with an assumption attached.

- Cabin is 77.5% blank, age 20% missing. Deleting rows would throw away most of
  the dataset.
- Use the MCAR/MAR/MNAR table: age leans MAR (29% missing in 3rd class vs 12% in
  1st), so median fill is a stated simplification, not a free move. Cabin is the
  MNAR case: its absence is the signal, hence the has-cabin flag.
- **Misconception**: "fill with the mean." Age is right-skewed; ask which
  passengers drag the mean and why the median ignores them.

### Slide 19: Extreme Fares: Detect, Then Interpret (1.5 min)

**Key message**: detect with a rule, test the judgment, then decide per model.

- The IQR fence (Q3 + 3 IQR = 101.41 pounds) flags 84 passengers (6.4%), up to
  the maximum fare of 512.33 pounds.
- The judgment test: their survival rate is 71.4% against the 38.2% base.
  These are real rich passengers, not typos - deleting them would delete the
  evidence for H2.
- The decision is per model: clip at the 99th percentile (262 pounds) for
  Logistic Regression, raw fare for trees, which only ask ordering questions.
- **Misconception**: "outliers are errors, remove them." Here the outliers
  carry the signal; always check before cutting.

### Slide 20: Feature Engineering Step One: Remove the Cheaters (2 min)

**Key message**: leakage is training on information that will not exist at
prediction time.

- Callback: "Remember the two suspicious columns?" Then trace the timeline: a
  real model must predict at "ship departs," but boat and body are recorded
  after the outcome is known.
- Concrete stat: 95% of survivors have a boat value versus about 1% of
  non-survivors. The column *is* the answer.
- We also drop home.dest and the raw ticket ID as near-unique noise - but only
  after extracting the ticket-group size, which feature engineering and grouped
  CV reuse later.
- **Ask the room**: "Why did we wait until now to drop them, instead of slide 6?"
  (Because the decision belongs to data preparation - and now you know enough
  to see why the score would lie.)

### Slide 21: Higher Score, Lower Trust (1.5 min)

**Key message**: the leak is not hypothetical - here is the same model with and
without it.

- Clean pre-outcome model: accuracy 0.788, AUC 0.840. Add boat/body indicators:
  accuracy 0.976, AUC 0.994. The score jumped because the answer was already in
  the features.
- Land the DGP lesson: ask of every column - when was it created, by whom, and
  would it exist before the prediction?
- **Misconception**: "maximize the metric." The cheater model maximizes the
  metric and is worthless.

### Slide 22: Feature Engineering: From Name to Title (2 min)

**Key message**: a useless-looking column can hide the strongest feature.

- Walk the actual extraction on the slide: "Allen, Miss. Elisabeth Walton" -
  split on the comma, split on the period, strip - "Miss". Three string
  operations, no machine learning.
- The 14 rare titles get bucketed into Rare: detail traded for stable counts.
- The payoff chart, then the callback that lands the whole arc: **Master means
  boy**, so the title recovers the children's signal that the age test on
  slide 15 could not see.
- **Ask the room**: "What other text columns in your own work hide structured
  signal?" (emails, URLs, product codes).
- **Misconception**: dropping `name` because it "looks useless." Ask students to
  read what sits between the comma and the period.

### Slide 23: Feature Engineering: The Numeric Decisions (1.5 min)

**Key message**: every engineered feature is a formula plus a stated assumption.

- Read each formula and its assumption: family_size counts the passenger
  themself (and is how the models will judge H3); is_alone flags the
  alone-or-not boundary; fare_per_person divides the per-ticket fare by the
  ticket-group size, assuming an equal split; has_cabin encodes missingness
  as signal.
- Land the closing line: every formula is a claim about the world. Saying the
  assumption out loud is what lets a reviewer attack the right thing.
- **Ask the room**: "Which of these four assumptions would you challenge
  first?" (The equal fare split is the most attackable.)

### Slides 24-25: Modeling Is Pattern Recognition / Model Choice (1.5 min)

**Key message**: a model finds repeated patterns; it cannot know if a pattern is
causal, leaked, or stable - that is what the rest of the workflow is for.

- Slide 24 is the framing beat: f(X) gives a probability of survival, nothing
  deeper. Read the two boxes: what it can do, what it cannot do alone.
- Slide 25 is the menu: no algorithm always wins. We pick LR (readable
  baseline), Random Forest (robust default), LightGBM (strong tabular
  competitor) because each tests a trade-off.
- **Misconception**: "always start with the most powerful model." A complex
  model that cannot beat your baseline is expensive noise (checklist step 5).

### Slide 26: Model 1, Logistic Regression (2 min)

**Key message**: a weighted sum of features squashed into a probability - and the
weights are the explanation.

- Walk the formula slowly: z is just a score built from the features; the
  sigmoid turns any score into a probability between 0 and 1. Point at the
  curve: very negative z means near 0, very positive means near 1.
- Each beta says how hard its feature pushes the odds up or down. That is why
  this model is readable, and why it is our trained baseline.
- Enhanced LR is the same formula fed the interactions we found in EDA.
- **Ask the room**: "What does a negative beta mean?" (The feature pushes
  toward death; check understanding before moving on.)
- **Misconception**: "regression in the name means it predicts numbers." It
  predicts a probability of a class - it is a classifier.

### Slides 27-28: Model 2, Random Forest / Model 3, LightGBM (2 min)

**Key message**: crowds of weak trees beat one memorizing tree, by voting or by
correcting each other.

- A decision tree just asks yes/no questions until it commits. One tree
  overfits, so we use hundreds.
- Random Forest: each tree sees a random slice of rows and features, then they
  vote. Independent mistakes cancel.
- LightGBM: trees are added one at a time, each fitted to the current
  ensemble's mistakes, scaled by a small learning rate. Read the update formula
  as "new model = old model + a small correction."
- **Misconception**: same as slide 25 - power without a baseline is noise.

### Slide 29: How Do We Keep Score? The Accuracy Trap (1.5 min)

**Key message**: on imbalanced data, accuracy flatters lazy models.

- Define the four cells (TP, FP, TN, FN) - everything else this session builds
  on them.
- The trap: "everyone died" has TP = 0 and still scores 61.8%, because accuracy
  counts the easy TN cell. Callback to slide 10.
- **Misconception**: "higher accuracy always means a better model." This slide
  exists to kill that idea before the results appear.

### Slide 30: Precision, Recall, F1, and AUC (1.5 min)

**Key message**: each formula answers one plain question about the rescue list.

- Precision: of everyone we put on the list, how many belonged? Recall: of the
  real survivors, how many did we find?
- F1 is their harmonic mean: high only when both are high. The all-died model
  has recall 0, so F1 = 0 - the laziness accuracy hid is now a zero.
- AUC: probability a random survivor outranks a random victim; no threshold
  involved.
- **Ask the room**: "Which would you maximize for a spam filter - precision or
  recall? And for a cancer screen?" (Opposite answers; costs decide.)

### Slide 31: How Well Did We Do? (2 min)

**Key message**: a score means nothing without a ladder of baselines under it.

- Climb the ladder: all-died 61.8%, gender rule 78.0%, base LR 80.6%, enhanced
  LR 80.5%, LightGBM 80.9%. The external mark is the published
  logistic-regression AUC range (0.83 to 0.86), not a leaderboard score.
- Callback: "Remember the rule you invented at slide 11? That is the 78% bar
  every model must clear."
- Our enhanced LR's AUC of 0.856 sits inside the published range; LightGBM
  reaches 0.864 in our CV setup.

### Slide 32: All Four Models Across Three Metrics (45 s)

**Key message**: good features compressed the gap complexity usually fills.

- Sweep the chart once: the spread between weakest and strongest is under 1.5 pp
  accuracy and 2 pp AUC. Let the smallness of the differences be the point.

### Slides 33-34: Why Explainability Is Not Optional / What It Means to Explain (2 min)

**Key message**: an explainable model can answer "why did you decide that?" -
and sometimes the law requires it.

- Open with the two scenarios: the loan rejection (GDPR makes an unexplainable
  rejection illegal) and the silent triage model with great AUC.
- Two kinds of answer: global (which features drive predictions overall) and
  local (why this one passenger). LR gives both straight from its coefficients;
  tree ensembles need extra tooling even for the global view.
- Why care: trust, debugging (an absurd explanation exposes a leak before
  deployment does), and regulation.
- **Ask the room**: "Who here has had to explain a black-box decision to an
  angry customer or a regulator?" Stories land this better than theory.

### Slide 35: The Complexity Tradeoff (1.5 min)

**Key message**: the AUC gap between explainable and black-box is 0.008 - is
that worth losing every explanation?

- LR 0.856 versus LightGBM 0.864 under random CV.
- Walk the "choose LR when / choose LightGBM when" columns.
- Tell the room to hold their verdict: grouped validation changes it on the next
  slide.

### Slide 36: A Subtler Leak: Families Share Fates (2 min)

**Key message**: leakage can hide in the split, not just in the features.

- 596 of 1,309 passengers (46%) shared a ticket; in 130 of 216 multi-passenger
  groups, everyone had the same outcome.
- Random CV grades the model partly on near-copies of training rows. Grouped CV
  keeps each ticket group in one fold.
- The punchline: under grouped CV the ranking flips - LR 0.848 beats LightGBM
  0.842. Part of the black box's edge was memorized families.
- **Ask the room**: "Where else do rows cluster like this?" (patients within
  hospitals, transactions within users, photos within sessions).

### Slide 37: One Plot to Rule Them All (1 min)

**Key message**: AUC measures ranking quality across all thresholds.

- Tie the axes back to slide 30: TPR is recall, FPR is the false-alarm rate,
  and the curve traces both as the threshold slides from 1 to 0.
- AUC 0.851 means: pick a random survivor and a random victim, and the model
  ranks the survivor higher 85% of the time.
- The dashed diagonal is a coin flip (0.50); distance from it is skill.

### Slide 38: Diagnose, Don't Just Score (1.5 min)

**Key message**: the off-diagonal cells tell you which mistakes the model makes.

- A false negative here is a real survivor predicted dead - in rescue-style
  problems, the expensive mistake.
- **Misconception**: a single accuracy number hides asymmetric costs. Ask which
  cell they would pay to shrink in a loan-default model.

### Slide 39: Explain the Model: Odds Ratios (1.5 min)

**Key message**: logistic regression coefficients translate into sentences a
stakeholder can repeat - the payoff slides 33-34 promised.

- Connect to slide 26's betas: odds are p/(1-p), and exponentiating a
  coefficient gives the factor by which one unit of that feature multiplies
  the odds.
- Sex has an odds ratio of about 5.9: being female multiplied the odds of
  survival by roughly six, holding everything else constant - and the sex-by-age
  and sex-by-class interaction terms add more on top.
- Practice the stakeholder sentence out loud with the class.

### Slides 40-41: Which Features Mattered? / MDI vs Permutation (2 min)

**Key message**: even the explanation method needs auditing.

- Slide 40: MDI ranks fare (0.240) and age (0.230) on top - surprising, given
  everything EDA said about sex and class. Pause on that surprise.
- Slide 41 resolves it: MDI is biased toward features with many split points.
  Permutation importance, which measures the real AUC drop, promotes title,
  sex, and class and demotes fare and age. The disagreement is the lesson.
- **Misconception**: "feature importance" is one number. Two methods, two
  rankings - always check what the method rewards.

### Slide 42: Are the Probabilities Honest? (1 min)

**Key message**: good ranking (AUC) does not guarantee honest probabilities.

- Points above the diagonal: under-confident; below: over-confident. LightGBM's
  worst miss is mid-range (predicted about 0.7, actual about 0.38).
- The Brier scores on this fold are nearly tied (LR 0.131, LightGBM 0.128), so
  the honest reading is: one fold's Brier is noisy, look at the curve.
- One-line scenario: an insurance pricing model needs calibrated probabilities,
  not just good ranking.

### Slide 43: Extension: From Correlation to Causation (1 min)

**Key message**: the model found historical associations, not causal mechanisms.

- Walk the ladder once: association (what we did), intervention (what an
  experiment would do), counterfactual (what the next slides simulate).
- Keep the portfolio framing honest: this work can prioritize, explain, and
  audit patterns; it cannot prove what would have happened under an
  intervention.
- **Misconception**: a large odds ratio proves cause. Re-anchor the room on the
  difference between prediction, explanation, and causal policy.

### Slide 44: Rung-1 Trap: Fare as a Confounder (1.5 min)

**Key message**: conditioning on class makes the fare signal collapse - the
signature of confounding.

- The table from slide 16 returns, now with its causal reading: +0.24 overall,
  +0.17 in first, +0.12 in second, -0.02 in third. Within classes the signal is
  a fraction of the raw correlation; in third class it even reverses.
- Class sets both the ticket price and the deck location. Paying more did not
  move anyone closer to a lifeboat.
- **Ask the room**: "What is the equivalent confounder in churn or credit data?"
  (tenure, income - anything that drives both the feature and the outcome).

### Slide 45: Rung 3 in Practice: A Counterfactual Simulation (1.5 min)

**Key message**: flip one feature for one real passenger and let the fitted model
re-predict - concrete, but not causal.

- The case: third-class male, age 30, fare 7.25 pounds, alone. As male: 10.0%.
  If female, all else fixed: 45.4%. A +35.4 point jump from one flip.
- Be precise about what this is: the model's learned pattern made tangible, with
  the sex coefficient absorbing every unmeasured factor that travels with sex.
- The one honest nuance: sex is the single feature with a real mechanism here -
  the evacuation protocol - which is why this simulation is worth showing at all.

### Slides 46-47: Key Takeaways / Final Answer (2 min)

**Key message**: the Titanic was the vehicle; the method is the destination.

- Re-read the takeaway bullets, then the closing line: you walked the full
  CRISP-DM loop today, minus deployment.
- Point at the transfer table: ICU admission, loan default, churn - same
  pipeline, different nouns. Then name the portfolio recommendation explicitly:
  enhanced Logistic Regression is the strongest business-facing choice because
  it is explainable and wins under grouped CV.
- End on the Final Answer slide and let it stand: women 72.7%, first class
  61.9%, children under 16 at 57.4%. Trust the answer only after you understand
  the data-generating process.
- Close with the challenge: "Your goal in the workbook is to push AUC past
  0.87. The next-steps list in the notebook conclusion tells you where to dig."

## Common student mistakes and how to coach them

From running the 8 workbook exercises (`titanic_student.ipynb`):

- **Exercise 3 (drop columns)**: students drop `name` along with the leaky
  columns because it "looks useless." Ask them to open one name and read what
  is between the comma and the period.
- **Exercise 4 (title extraction)**: off-by-one string splits (`split(".")` on
  the whole name first). Coach with the hint's order: split on the comma first,
  then the period, then strip.
- **Exercise 5 (family size)**: forgetting the +1 for the passenger themself;
  the expected-output line (Allison family = 4) catches it immediately.
- **Exercise 6 (age imputation)**: reaching for the mean. Ask: "Which ages drag
  the mean and why does the median ignore them?"
- **Exercise 7 (Random Forest)**: copying the LR pipeline including the scaler.
  Use the think-about-it box: a split like `fare > 31.0` only asks an ordering
  question, so trees do not care about scale.
- **Reading results**: trusting accuracy alone. Send them back to the confusion
  matrix and ask them to name the expensive mistake.

## Differentiation

- **Stuck students**: every exercise has a CHECKPOINT cell that applies the
  reference solution and keeps the notebook runnable, so nobody is blocked.
  Encourage one honest attempt before running it.
- **Fast students**: point them at the conclusion's next-steps list - predict
  age from title instead of the global median, tune the decision threshold,
  try stacking LR with LightGBM, or re-tune hyperparameters inside the grouped
  CV from section 4.9. The stated stretch goal is AUC above 0.87.
