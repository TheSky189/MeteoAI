# Experimental inference
POST /api/v1/ai/correct accepts explicit station, provider, numerical model, forecast high/low, precipitation, probability (0–1) and lead (1–7). It returns baseline values unless a matching trusted artifact and report exist. Set METEOAI_MODEL_DIR to a local trusted directory containing target JSON and joblib files; install matching ML dependencies. Never load untrusted joblib files. This is not yet connected to the public frontend.

Historical hourly archives can be exported using ml.historical.export(conn,path). Complete local days are required, including daylight-saving transitions. Retrospective archives do not prove exact feature or label availability; this export is deliberately incompatible with the prospective training schema until provenance is verified. No fabricated timestamps are added.

Rain calibration uses a wet-day threshold of 0.1 mm and Brier score. Trace/unknown precipitation is excluded. The numerical probability baseline may refer to a different provider event definition, so comparisons are experimental.

No real-world model has been fitted yet. Actual training requires sufficient verified observations and forecast snapshots. CI tests are offline and do not establish forecast skill.
