from flask import Flask, request, render_template
import pandas as pd
import joblib
import os
from functools import lru_cache
from pathlib import Path

from validation import parse_vehicle_input

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent

# تحميل النموذج
try:
    model_path = BASE_DIR / 'trained_model.pkl'
    model_data = joblib.load(model_path)
    model = model_data['model']
    scaler = model_data['scaler']
    features = model_data['feature_names']
    test_score = model_data.get('test_score', None)
    print("تم تحميل النموذج بنجاح")
except Exception:
    app.logger.exception("Failed to load the trained model")
    model = None
    test_score = None


@lru_cache(maxsize=1)
def _load_dataset_cached():
    df = pd.read_csv(
        BASE_DIR / "Automobile.csv",
        usecols=features + ['horsepower']
    )
    df = df.dropna(subset=['horsepower'])
    return df


# دالة  المقارنة
@lru_cache(maxsize=1)
def get_top_10_comparison():
    try:
        df = _load_dataset_cached()
        df_sample = df.head(10)
        input_scaled = scaler.transform(df_sample[features])
        predictions = model.predict(input_scaled)

        rows = []
        for i in range(len(df_sample)):
            row = df_sample.iloc[i]
            error = abs(row['horsepower'] - predictions[i])
            rows.append({
                'number': i + 1,
                'mpg': row['mpg'],
                'cylinders': row['cylinders'],
                'displacement': row['displacement'],
                'acceleration': row['acceleration'],
                'model_year': row['model_year'],
                'actual': round(row['horsepower']),
                'predicted': round(predictions[i]),
                'error': round(error),
                'is_high_error': error > 15,
            })

        return rows
    except Exception:
        app.logger.exception("Failed to build the comparison rows")
        return []



@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        try:
            if model is None:
                raise Exception("النموذج غير متوفر حالياً")

            # جمع البيانات والتحقق منها
            data = parse_vehicle_input(request.form)

            # التنبؤ
            input_df = pd.DataFrame([data])[features]
            input_scaled = scaler.transform(input_df)
            prediction = model.predict(input_scaled)[0]
            prediction = max(50, min(500, round(prediction)))

            # الحصول على جدول المقارنة
            comparison_rows = get_top_10_comparison()

            return render_template('result.html', 
                                 title="نتيجة التوقع",
                                 prediction=prediction,
                                 data=data,
                                 test_score=test_score,
                                 comparison_rows=comparison_rows)

        except ValueError as ve:
            return render_template('error.html',
                                 title="خطأ في الإدخال",
                                 error_title="خطأ في الإدخال",
                                 error_message=str(ve))

        except Exception:
            app.logger.exception("Prediction request failed")
            return render_template('error.html',
                                 title="حدث خطأ",
                                 error_title="حدث خطأ",
                                 error_message="تعذر إكمال التوقع حالياً. حاول مرة أخرى لاحقاً.")

    return render_template('form.html', title="توقع قوة المحرك")


if __name__ == '__main__':
    app.run(
        host=os.getenv('FLASK_HOST', '127.0.0.1'),
        port=int(os.getenv('PORT', '5000')),
        debug=os.getenv('FLASK_DEBUG') == '1',
    )
