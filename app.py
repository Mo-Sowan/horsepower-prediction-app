from flask import Flask, request, render_template
import pandas as pd
import joblib
from functools import lru_cache
from pathlib import Path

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
except Exception as e:
    print(f"خطأ في تحميل النموذج: {e}")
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

        rows = ""
        for i in range(len(df_sample)):
            row = df_sample.iloc[i]
            error = abs(row['horsepower'] - predictions[i])
            row_color = '#ffdddd' if error > 15 else '#ddffdd'  # تلوين حسب حجم الخطأ

            rows += f"""
            <tr style="background-color: {row_color}">
                <td>{i + 1}</td>
                <td>{row['mpg']}</td>
                <td>{row['cylinders']}</td>
                <td>{row['displacement']}</td>
                <td>{row['acceleration']}</td>
                <td>{row['model_year']}</td>
                <td>{round(row['horsepower'])}</td>
                <td>{round(predictions[i])}</td>
                <td>{round(error)}</td>
            </tr>
            """

        table = f"""
        <h3>مقارنة بين القيم الحقيقية والتوقعات (أول 10 صفوف)</h3>
        <table>
            <tr>
                <th>#</th>
                <th>MPG</th>
                <th>الأسطوانات</th>
                <th>السعة</th>
                <th>التسارع</th>
                <th>السنة</th>
                <th>الحصان الحقيقي</th>
                <th>الحصان المتوقع</th>
                <th>الفرق</th>
            </tr>
            {rows}
        </table>
        """
        return table
    except Exception as e:
        print("Error in get_top_10_comparison:", e)
        return ""



@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        try:
            if model is None:
                raise Exception("النموذج غير متوفر حالياً")

            # جمع البيانات والتحقق منها
            data = {
                'mpg': float(request.form['mpg']),
                'cylinders': int(request.form['cylinders']),
                'displacement': float(request.form['displacement']),
                'acceleration': float(request.form['acceleration']),
                'model_year': int(request.form['model_year'])
            }

            # التحقق من النطاقات
            if not (10 <= data['mpg'] <= 50):
                raise ValueError("قيمة MPG يجب أن تكون بين 10 و 50")
            if not (4 <= data['cylinders'] <= 12):
                raise ValueError("عدد الاسطوانات يجب أن يكون بين 4 و 12")
            if data['displacement'] <= 0:
                raise ValueError("سعة المحرك يجب أن تكون قيمة موجبة")

            # التنبؤ
            input_df = pd.DataFrame([data])[features]
            input_scaled = scaler.transform(input_df)
            prediction = model.predict(input_scaled)[0]
            prediction = max(50, min(500, round(prediction)))

            # الحصول على جدول المقارنة
            comparison_table = get_top_10_comparison()

            return render_template('result.html', 
                                 title="نتيجة التوقع",
                                 prediction=prediction,
                                 data=data,
                                 test_score=test_score,
                                 comparison_table=comparison_table)

        except ValueError as ve:
            return render_template('error.html',
                                 title="خطأ في الإدخال",
                                 error_title="خطأ في الإدخال",
                                 error_message=str(ve))

        except Exception as e:
            return render_template('error.html',
                                 title="حدث خطأ",
                                 error_title="حدث خطأ",
                                 error_message=str(e))

    return render_template('form.html', title="توقع قوة المحرك")


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
