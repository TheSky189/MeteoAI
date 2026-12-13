# Web dashboard preview

The dashboard supports Spanish, Catalan, English and Simplified Chinese. Language and up to 20 favorite locations are stored locally in the browser, not synchronized to an account. Location search still uses Spanish provider results. GPS requires browser permission. The interactive temperature/rain chart is based on the next 24 forecast hours.

The MapLibre map displays the forecast location using OpenFreeMap basemap tiles. It is not a radar, precipitation or wind overlay. External map tiles require network access; review provider usage terms before public deployment.

The weather page still displays original numerical forecasts. Model directory status does not establish that a valid trained model exists.

CI has opt-in actual ML-library and Spark/Parquet smoke tests on synthetic fixtures. Live observations and prospective label availability are required for real training; the synthetic tests do not establish forecast accuracy.
