# Lab 17 Dataset Notes --- Equipment Inspection Decision-Support API

## Dataset

The default Lab 17 pathway reuses the synthetic equipment-inspection
dataset introduced in earlier AI-216 machine-learning labs.

File included in this package:

-   `AI216_Lab17_Starter_Project/data/equipment_inspections.csv`

The dataset contains 240 synthetic labeled records and the following
columns. It intentionally includes missing feature values in 38 rows (39
missing cells in total): `site` (4), `machine_type` (5), `temperature_c`
(12), `vibration_mm_s` (10), and `days_since_service` (8). The target
and `record_id` have no missing values in the supplied file.

  ----------------------------------------------------------------------------
  Column                 Type              Role              Meaning
  ---------------------- ----------------- ----------------- -----------------
  `record_id`            string            Identifier        Unique
                                                             teaching-record
                                                             ID; validate it,
                                                             but do not use it
                                                             as a model
                                                             feature.

  `site`                 categorical       Feature           Fictional site
                                                             label.

  `machine_type`         categorical       Feature           Fictional
                                                             equipment
                                                             category.

  `temperature_c`        numeric           Feature           Temperature in
                                                             Celsius.

  `vibration_mm_s`       numeric           Feature           Vibration
                                                             measurement.

  `runtime_hours`        numeric           Feature           Accumulated
                                                             runtime hours.

  `days_since_service`   numeric           Feature           Days since
                                                             recorded service.

  `needs_inspection`     binary            Target            Synthetic
                                                             teaching label: 0
                                                             or 1.
  ----------------------------------------------------------------------------

## Important limitations

-   The data is synthetic and was created for programming and
    machine-learning instruction.
-   The labels are not based on real equipment inspections or an
    authoritative maintenance process.
-   The dataset is not representative evidence of real industrial
    equipment behavior.
-   A model trained on this data must not be used to certify equipment
    as safe, control machinery, trigger autonomous shutdowns, or replace
    qualified maintenance procedures.
-   The API response should require human review and clearly communicate
    the teaching-only limitation.

## Recommended student handling

1.  Inspect the file before training.
2.  Validate required columns and data types.
3.  Check for missing target values and duplicate `record_id` values.
    Record missing feature counts; do not discard or pre-impute them
    automatically.
4.  Exclude `record_id` from the model feature matrix.
5.  Split the data before fitting preprocessing. Fit numeric and
    categorical imputers inside the training pipeline so test data does
    not influence imputation statistics.
6.  Compare a simple baseline with a candidate model.
7.  Report metrics and error cases without inventing a success
    threshold.
8.  Document the dataset's limitations in the evaluation report and
    model card.

## Alternative project pathway

Students using an instructor-approved dataset must prepare equivalent
dataset notes that describe:

-   data source and authorization;
-   field meanings and units;
-   identifiers, features, and targets;
-   missing-value and invalid-value policies;
-   privacy or licensing constraints;
-   known sampling and labeling limitations.

Do not place confidential or personally identifying data in a public
course repository.
