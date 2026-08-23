import os
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, render_template, request

from validation import parse_vehicle_input


app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent

VEHICLE_PRESETS = (
    {
        'id': 'city',
        'name': 'مدمجة للمدينة',
        'description': 'خفيفة واقتصادية للاستخدام اليومي',
        'image': 'images/city-hatchback.png',
        'values': {
            'mpg': 35,
            'cylinders': 4,
            'displacement': 100,
            'acceleration': 17,
            'model_year': 1982,
        },
    },
    {
        'id': 'family',
        'name': 'SUV عائلية',
        'description': 'مساحة أكبر وأداء متوازن',
        'image': 'images/family-suv.png',
        'values': {
            'mpg': 20,
            'cylinders': 6,
            'displacement': 250,
            'acceleration': 14,
            'model_year': 1980,
        },
    },
    {
        'id': 'sport',
        'name': 'كوبيه رياضية',
        'description': 'محرك أكبر واستجابة أسرع',
        'image': 'images/performance-coupe.png',
        'values': {
            'mpg': 15,
            'cylinders': 8,
            'displacement': 350,
            'acceleration': 11,
            'model_year': 1978,
        },
    },
)


try:
    model_data = joblib.load(BASE_DIR / 'trained_model.pkl')
    model = model_data['model']
    scaler = model_data['scaler']
    features = model_data['feature_names']
    test_score = model_data.get('test_score')
    print('تم تحميل النموذج بنجاح')
except Exception:
    app.logger.exception('Failed to load the trained model')
    model = None
    scaler = None
    features = []
    test_score = None


def performance_profile(horsepower: int) -> str:
    if horsepower < 100:
        return 'اقتصادية وهادئة'
    if horsepower < 160:
        return 'متوازنة للاستخدام اليومي'
    if horsepower < 220:
        return 'أداء قوي'
    return 'أداء عالٍ'


@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        try:
            if model is None or scaler is None:
                raise RuntimeError('النموذج غير متوفر حالياً')

            data = parse_vehicle_input(request.form)
            preset_id = request.form.get('vehicle_preset', 'city')
            vehicle = next(
                (preset for preset in VEHICLE_PRESETS if preset['id'] == preset_id),
                VEHICLE_PRESETS[0],
            )

            model_input = data.copy()
            model_input['model_year'] -= 1900
            input_df = pd.DataFrame([model_input])[features]
            input_scaled = scaler.transform(input_df)
            prediction = model.predict(input_scaled)[0]
            prediction = max(50, min(500, round(prediction)))

            return render_template(
                'result.html',
                title='نتيجة التوقع',
                prediction=prediction,
                data=data,
                test_score=test_score,
                vehicle=vehicle,
                performance_label=performance_profile(prediction),
            )
        except ValueError as exc:
            return render_template(
                'error.html',
                title='خطأ في الإدخال',
                error_title='تحقق من المواصفات',
                error_message=str(exc),
            )
        except Exception:
            app.logger.exception('Prediction request failed')
            return render_template(
                'error.html',
                title='حدث خطأ',
                error_title='تعذر إكمال التوقع',
                error_message='حاول مرة أخرى بعد لحظات.',
            )

    return render_template(
        'form.html',
        title='توقع قوة المحرك',
        presets=VEHICLE_PRESETS,
    )


if __name__ == '__main__':
    app.run(
        host=os.getenv('FLASK_HOST', '127.0.0.1'),
        port=int(os.getenv('PORT', '5000')),
        debug=os.getenv('FLASK_DEBUG') == '1',
    )
