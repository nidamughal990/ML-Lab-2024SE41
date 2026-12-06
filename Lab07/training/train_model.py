"""Prepare the Lab 06 listings and train the reusable Lab 07 price model."""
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
REFERENCE_YEAR = 2020
NUMERIC = ['Year', 'Log_KM', 'Age_Squared', 'Age_KM']
CATEGORICAL = ['Brand', 'Model', 'Condition', 'Fuel', 'Registered City', 'Transaction Type']
FEATURES = NUMERIC + CATEGORICAL

def prepare(raw):
    df = raw.copy()
    for col in CATEGORICAL:
        df[col] = df[col].fillna('Unknown').astype(str).str.strip()
    df['Condition'] = df['Condition'].str.title()
    df['Fuel'] = df['Fuel'].str.title().replace({'Cng':'CNG', 'Lpg':'LPG'})
    for col in ['Year', 'KMs Driven', 'Price_lakh']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df = df.dropna(subset=['Year', 'Price_lakh'])
    df = df[(df['Price_lakh'] > 0) & df['Year'].between(1915, REFERENCE_YEAR)]
    df = df[df['Condition'].isin(['New', 'Used'])]
    df['KMs Driven'] = df['KMs Driven'].where(df['KMs Driven'].between(0, 1_000_000))
    # New vehicles are treated as zero-kilometre vehicles for training as well as prediction.
    df.loc[df['Condition'].eq('New'), 'KMs Driven'] = 0
    df['Age'] = REFERENCE_YEAR - df['Year']
    df['Log_KM'] = np.log1p(df['KMs Driven'].fillna(df['KMs Driven'].median()))
    df['Age_Squared'] = df['Age'] ** 2
    df['Age_KM'] = df['Age'] * df['Log_KM']
    return df

def main():
    OUT.mkdir(exist_ok=True)
    raw = pd.read_csv(DATA)
    df = prepare(raw)
    prepared_columns = ['Brand','Model','Condition','Fuel','Registered City','Transaction Type','Year','KMs Driven','Age','Log_KM','Age_Squared','Age_KM','Price_lakh']
    df[prepared_columns].to_csv(ROOT / 'data' / 'prepared_cars.csv', index=False)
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
    # Multiple Linear Regression with age, mileage and age–mileage features.
    model = Pipeline([('preparation', prep), ('regression', LinearRegression())])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    metrics = {
        'algorithm':'Multiple Linear Regression',
        'train_rows':int(len(X_train)), 'test_rows':int(len(X_test)), 'rows_used':int(len(df)),
        'mae_lakh':round(float(mean_absolute_error(y_test,pred)),4),
        'rmse_lakh':round(float(mean_squared_error(y_test,pred)**.5),4),
        'r2':round(float(r2_score(y_test,pred)),4),
        'split':{'test_size':0.2,'random_state':42}
    }
    joblib.dump(model, OUT/'model.joblib')
    catalogue = raw.copy()
    for c in ['Brand','Model','Condition','Fuel','Registered City','Transaction Type']:
        catalogue[c] = catalogue[c].fillna('Unknown').astype(str).str.strip()
    catalogue['Condition'] = catalogue['Condition'].str.title()
    catalogue['Fuel'] = catalogue['Fuel'].str.title().replace({'Cng':'CNG','Lpg':'LPG'})
    brand_models = {str(b):sorted(g['Model'].dropna().astype(str).unique().tolist(),key=str.casefold) for b,g in catalogue.groupby('Brand')}
    brands = sorted(brand_models,key=str.casefold)
    models = sorted(catalogue['Model'].dropna().astype(str).unique().tolist(),key=str.casefold)
    years = pd.to_numeric(raw['Year'],errors='coerce').dropna()
    options = {
      'brands':brands,'models_by_brand':brand_models,'brand_models':brand_models,'models':models,
      'brand_count':len(brands),'model_count':len(models),
      'fuels':sorted(catalogue['Fuel'].dropna().unique().tolist(),key=str.casefold),
      'fuel_types':sorted(catalogue['Fuel'].dropna().unique().tolist(),key=str.casefold),
      'conditions':['New','Used'],
      'cities':sorted(catalogue['Registered City'].dropna().unique().tolist(),key=str.casefold),
      'transaction_types':sorted(catalogue['Transaction Type'].dropna().unique().tolist(),key=str.casefold),
      'year_min':int(years.min()),'year_max':int(years.max()),'year_range':[int(years.min()),int(years.max())],
      'km_min':0,'km_max':1000000,'kilometers_range':[0,1000000],'reference_year':REFERENCE_YEAR,
      'listing_count':int(len(df))
    }
    metadata = {
      'project':'AutoVista Pakistan','source_lab':'Lab 06 — Multiple Linear Regression',
      'model_version':'4.0.0','training_code_version':'4.0.0','saved_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
      'source_dataset':'data/pakistan_used_cars_clean.csv','source_collection_year':2020,
      'age_reference_year':REFERENCE_YEAR,'algorithm':'sklearn.linear_model.LinearRegression',
      'features':FEATURES,'target':'Price_lakh','rows_used':int(len(df)),
      'brand_count':len(brands),'model_count':len(models),
      'training_method':'All valid supplied listings; 80/20 held-out split; random_state=42; numeric median imputation; categorical most-frequent imputation; one-hot encoding for Brand, Model, Condition, Fuel, Registered City and Transaction Type; LinearRegression; year, log-mileage and age-mileage features',
      'software_versions':{'python':platform.python_version(),'pandas':pd.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__},
      'limitations':['Source listings are historical and collected around 2020.','The estimate is not a live 2026 dealer quote; exact trim, inspection and market changes can affect value.']
    }
    (OUT/'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
    (OUT/'options.json').write_text(json.dumps(options,indent=2),encoding='utf-8')
    (OUT/'metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    (OUT/'input_schema.json').write_text(json.dumps({'required':['brand','model','condition','fuel','city','transaction_type','year','kilometers'],'features':FEATURES,'year_min':options['year_min'],'year_max':options['year_max'],'km_min':0,'km_max':1000000,'conditions':options['conditions']},indent=2),encoding='utf-8')
    print(json.dumps(metrics,indent=2)); print(f"Catalogue: {len(brands)} brands / {len(models)} models")

if __name__ == '__main__': main()
