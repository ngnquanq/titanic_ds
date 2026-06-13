# Business Impact: Titanic Survival Prediction

## Executive framing

This project is a retrospective case study for practicing a professional data
science workflow. The model is not a real rescue system: every outcome is already
known, and the dataset describes a historical disaster. The business value is in
showing how an analyst turns messy records into an auditable recommendation.

## Stakeholder and decision

**Stakeholder**: an operations or risk leader who needs to prioritize limited
resources using incomplete passenger records.

**Decision question**: given the information available before the outcome, which
passengers should be prioritized for follow-up or intervention?

**Practical constraint**: mistakes are asymmetric. In a rescue-style framing, a
false negative is more costly than a false positive because it means a real
survivor candidate was missed. That does not mean recall should be maximized at
any cost; it means the decision threshold should be chosen from the precision and
recall trade-off, not accepted blindly at 0.5.

## Recommendation

Use the enhanced Logistic Regression model as the recommended portfolio model.

- It beats the gender-rule baseline while staying explainable.
- Its random-CV AUC is close to LightGBM: 0.856 versus 0.864.
- Under ticket-grouped CV, the ranking flips: enhanced LR reaches 0.848 AUC
  while LightGBM drops to 0.842.
- Its coefficients translate into stakeholder-ready statements, such as odds
  ratios for sex, class, title, and family features.

The business lesson is that the best model is not always the highest leaderboard
number. When rows are clustered, decisions are sensitive, and explanations matter,
a slightly simpler model can be the stronger recommendation.

## Workflow impact

The repo demonstrates the habits that make a data science result credible:

- define baselines before modeling;
- identify and remove data leakage;
- compare simple and complex models on the same metrics;
- test whether random cross-validation is optimistic;
- diagnose errors with confusion matrices and calibration;
- document limitations before making recommendations.

## Limitations

- The analysis is associative, not causal. The model learns historical patterns;
  it does not prove that changing a feature would change survival.
- The dataset is retrospective and historically sensitive. It should be used for
  education and workflow demonstration, not operational decision-making.
- The notebook uses cross-validation rather than a locked external test set. It
  includes grouped CV and nested CV sections to show how a more rigorous workflow
  would reduce optimism.
