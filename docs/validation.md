# Validation preview
The location map offers a bounded 3×3 numerical forecast grid for temperature, precipitation and wind. It is not radar and does not interpolate between points. Grid requests are explicit and cached.
The retrospective experiment evaluates real historical CSV records when supplied, with a chronological split and embargo. It never writes deployable artifacts or claims prospective accuracy. Run ml.historical.export first, then python -m ml.retrospective --dataset data/historical.csv. A verified AEMET key and sufficient actual data are still required; no real-data fit has been executed.
The location AI endpoint requires an explicitly configured station ID and coordinates and only matches within 0.01 degrees. The UI displays no correction for missing or rejected models. Configure trusted artifacts separately as described in deployment-ml.md.
Browser tests mock API failures to verify error handling and browser persistence; they do not prove live provider availability.
