# Objective comparison before fitting

Add a direct ranker. On exactly the same support, fit a regularized linear model to within-call feature differences targeting a unit margin between changed and unchanged outcomes. If no such pair exists, fall back to the baseline. Compare family-averaged contrast ranking with the probability learner. A win on ranking does not establish probability calibration. For regularization tuning use the first grid for support and the second for evaluation within development families.
