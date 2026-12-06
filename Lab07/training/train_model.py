"""Train the AutoVista Lab 07 model from every usable supplied Lab 06 row."""
from datetime import datetime, timezone
from pathlib import Path
import json, platform
import joblib, numpy as np, pandas as pd, sklearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'pakistan_used_cars_clean.csv'
OUT = ROOT / 'saved-model'
OUT.mkdir(exist_ok=True)
DATA_OUT = ROOT / 'data'
DATA_OUT.mkdir(exist_ok=True)
REFERENCE_YEAR = 2020
NUMERIC = ['Age', 'KM_k']
CATEGORICAL = ['Brand', 'Model', 'Condition', 'Fuel', 'Registered City']
FEATURES = NUMERIC + CATEGORICAL

def main():
    raw = pd.read_csv(DATA)
    needed = ['Brand','Model','Condition','Fuel','Registered City','Year','KMs Driven','Price_lakh']
    missing = [c for c in needed if c not in raw.columns]
    if missing: raise ValueError(f'Missing columns: {missing}')
    df = raw.copy()
    for c in ['Brand','Model','Condition','Fuel','Registered City']:
        df[c] = df[c].astype('string').str.strip()
    df['Condition'] = df['Condition'].str.title()
    df['Fuel'] = df['Fuel'].str.title().replace({'Cng':'CNG', 'Lpg':'LPG'})
    for c in ['Year','KMs Driven','Price_lakh']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df = df.dropna(subset=['Brand','Model','Condition','Fuel','Year','Price_lakh'])
    df = df[(df['Price_lakh'] > 0) & df['Year'].between(1915, REFERENCE_YEAR)]
    df = df[df['Condition'].isin(['New','Used'])]
    df['Age'] = REFERENCE_YEAR - df['Year']
    df['KM_k'] = df['KMs Driven'] / 1000
    # Keep missing mileage for imputation; discard only physically invalid recorded values.
    df = df[df['KMs Driven'].isna() | df['KMs Driven'].between(0, 1_000_000)]

    # Export the prepared dataset as a separate Lab 07 deliverable. This is
    # the cleaned, validated and feature-engineered table used for training.
    prepared_columns = ['Brand', 'Model', 'Condition', 'Fuel', 'Registered City',
                        'Year', 'KMs Driven', 'Age', 'KM_k', 'Price_lakh']
    prepared = df[prepared_columns].copy()
    prepared.to_csv(DATA_OUT / 'prepared_cars.csv', index=False)
    prep_summary = {
        'source_file': 'data/pakistan_used_cars_clean.csv',
        'output_file': 'data/prepared_cars.csv',
        'reference_year': REFERENCE_YEAR,
        'source_rows': int(len(raw)),
        'prepared_rows': int(len(prepared)),
        'rows_removed': int(len(raw) - len(prepared)),
        'columns': prepared_columns,
        'features_used_by_model': FEATURES,
        'target': 'Price_lakh',
        'steps': [
            'Trim whitespace from categorical text fields.',
            'Standardize Condition and Fuel labels.',
            'Convert Year, KMs Driven and Price_lakh to numeric values.',
            'Remove rows missing required brand, model, condition, fuel, year or price.',
            'Keep only positive prices and years from 1915 through 2020.',
            'Keep only New and Used condition records.',
            'Create Age = 2020 - Year and KM_k = KMs Driven / 1000.',
            'Keep missing mileage for median imputation; remove recorded mileage outside 0–1,000,000 km.'
        ],
        'missing_value_handling': {
            'KMs Driven': 'Retained when missing; numeric median imputation occurs inside the saved model pipeline.',
            'categorical_features': 'Most-frequent imputation occurs inside the saved model pipeline.'
        },
        'note': 'Prepared table is the cleaned and feature-engineered dataset before the 80/20 train-test split.'
    }
    (DATA_OUT / 'preparation_summary.json').write_text(json.dumps(prep_summary, indent=2), encoding='utf-8')

    X, y = df[FEATURES], df['Price_lakh'].astype(float)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.2, random_state=42)
    numeric_pipe = Pipeline([('imputer', SimpleImputer(strategy='median'))])
    category_pipe = Pipeline([
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', OneHotEncoder(handle_unknown='ignore', min_frequency=2))
    ])
    prep = ColumnTransformer([
        ('numeric', numeric_pipe, NUMERIC),
        ('categorical', category_pipe, CATEGORICAL)
    ])
    model = Pipeline([('preparation', prep), ('regression', LinearRegression())])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    # Count usable training examples for each brand/model pair. These counts
    # let the API warn when an estimate is based on sparse evidence.
    support_frame = X_train[['Brand', 'Model']].copy()
    pair_counts = (support_frame.groupby(['Brand', 'Model']).size().reset_index(name='count'))
    support_counts = {f"{row.Brand}|||{row.Model}": int(row.count) for row in pair_counts.itertuples(index=False)}
    metrics = {
        'algorithm':'Multiple Linear Regression', 'train_rows':int(len(X_train)), 'test_rows':int(len(X_test)),
        'rows_used':int(len(df)), 'mae_lakh':round(float(mean_absolute_error(y_test,pred)),4),
        'rmse_lakh':round(float(mean_squared_error(y_test,pred)**.5),4), 'r2':round(float(r2_score(y_test,pred)),4),
        'split':{'test_size':0.2,'random_state':42}
    }
    joblib.dump(model, OUT/'model.joblib')
    # Catalogue intentionally comes from the complete original cleaned file, not the training split.
    catalogue_df = raw.copy()
    for c in ['Brand','Model','Condition','Fuel','Registered City']:
        catalogue_df[c] = catalogue_df[c].astype('string').str.strip()
    catalogue_df['Condition'] = catalogue_df['Condition'].str.title()
    catalogue_df['Fuel'] = catalogue_df['Fuel'].str.title().replace({'Cng':'CNG', 'Lpg':'LPG'})
    brand_models = {}
    for brand, group in catalogue_df.dropna(subset=['Brand','Model']).groupby('Brand'):
        brand_models[str(brand)] = sorted(group['Model'].dropna().astype(str).unique().tolist(), key=str.casefold)
    brands = sorted(brand_models, key=str.casefold)
    models = sorted(catalogue_df['Model'].dropna().astype(str).unique().tolist(), key=str.casefold)
    fuels = sorted(catalogue_df['Fuel'].dropna().astype(str).unique().tolist(), key=str.casefold)
    years = pd.to_numeric(raw['Year'], errors='coerce').dropna()
    options = {
        'brands':brands,'models_by_brand':brand_models,'brand_models':brand_models,'models':models,
        'model_count':len(models),'brand_count':len(brands),'fuels':fuels,'fuel_types':fuels,
        'conditions':['New','Used'],'cities':sorted(catalogue_df['Registered City'].dropna().astype(str).unique().tolist(), key=str.casefold),'year_min':int(years.min()),'year_max':int(years.max()),
        'year_range':[int(years.min()),int(years.max())],'km_min':0,'km_max':1000000,
        'kilometers_range':[0,1000000],'reference_year':REFERENCE_YEAR
    }
    metadata = {
        'project':'AutoVista Pakistan','source_lab':'Lab 06 — Multiple Linear Regression',
        'model_version':'3.2.0', 'training_code_version':'3.2.0','saved_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'source_dataset':'data/pakistan_used_cars_clean.csv','source_dataset_origin':'Cleaned OLX Pakistan car listings supplied for Lab 06',
        'source_collection_year':2020,'age_reference_year':REFERENCE_YEAR,'algorithm':'sklearn.linear_model.LinearRegression',
        'features':FEATURES,'target':'Price_lakh','rows_used':int(len(df)),'brand_count':len(brands),'model_count':len(models),
        'training_method':'80/20 train_test_split; random_state=42; numeric median imputation; categorical most-frequent imputation; one-hot encoding; LinearRegression',
        'software_versions':{'python':platform.python_version(),'pandas':pd.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'joblib':joblib.__version__},
        'limitations':['The supplied listings are historical 2020 data, not current market prices.','The result is an educational estimate, not a guaranteed valuation.','Rare brands/models may have less reliable estimates.'],
        'support_warning_threshold':10, 'brand_model_training_counts':support_counts
    }
    # Save exact-model/year price evidence. The API uses this as a data-grounded
    # correction so rare models are not pulled toward unrelated mass-market cars.
    evidence = df.groupby(['Brand','Model','Year','Registered City'], dropna=False)['Price_lakh'].agg(['median','count','min','max']).reset_index()
    evidence_rows = [{ 'brand': str(r.Brand), 'model': str(r.Model), 'year': int(r.Year), 'city': str(r['Registered City']), 'median_lakh': round(float(r['median']), 4), 'count': int(r['count']), 'min_lakh': round(float(r['min']), 4), 'max_lakh': round(float(r['max']), 4) } for _, r in evidence.iterrows()]
    (OUT/'price_evidence.json').write_text(json.dumps(evidence_rows, ensure_ascii=False), encoding='utf-8')
    (OUT/'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
    (OUT/'options.json').write_text(json.dumps(options,indent=2),encoding='utf-8')
    (OUT/'metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    (OUT/'input_schema.json').write_text(json.dumps({'required':['brand','model','condition','fuel','city','year','kilometers'],'features':FEATURES,'year_min':options['year_min'],'year_max':options['year_max'],'km_min':0,'km_max':1000000,'conditions':options['conditions']},indent=2),encoding='utf-8')
    print(json.dumps(metrics,indent=2)); print(f"Catalogue: {len(brands)} brands / {len(models)} models")

if __name__ == '__main__': main()
