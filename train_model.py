import pandas as pd
import joblib
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent

# قراءة البيانات من ملف CSV مع تحديد الأعمدة والأنواع لتسريع التحميل
df = pd.read_csv(
    BASE_DIR / "Automobile.csv",
    usecols=["mpg", "cylinders", "displacement", "acceleration", "model_year", "horsepower"],
    dtype={
        "mpg": "float32",
        "cylinders": "int16",
        "displacement": "float32",
        "acceleration": "float32",
        "model_year": "int16",
        "horsepower": "float32",
    },
)

# حذف الصفوف التي تحتوي على قيم مفقودة في عمود 'horsepower'
df = df.dropna(subset=['horsepower'])

# اختيار الأعمدة التي ستستخدم كمدخلات للنموذج (الميزات)
X = df[['mpg', 'cylinders', 'displacement', 'acceleration', 'model_year']]
# العمود الهدف الذي نحاول توقعه (القوة الحصانية)
y = df['horsepower']

# تحجيم البيانات لتقليل الفروقات بين القيم وتحسين أداء النموذج
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# تقسيم البيانات إلى مجموعة تدريب واختبار بنسبة 80/20
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

# إنشاء نموذج Random Forest وتدريبه مع تفعيل التوازي على جميع الأنوية
model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

# حساب دقة النموذج على بيانات التدريب والاختبار
train_score = model.score(X_train, y_train)
test_score = model.score(X_test, y_test)
print(f"دقة النموذج على بيانات التدريب: {train_score:.2f}")
print(f"دقة النموذج على بيانات الاختبار: {test_score:.2f}")

# حفظ النموذج مع المحول (scaler) وأسماء الأعمدة والدقة في ملف مع ضغط لتسريع التحميل لاحقًا
joblib.dump({
    'model': model,
    'scaler': scaler,
    'feature_names': X.columns.tolist(),
    'test_score': test_score
}, BASE_DIR / 'trained_model.pkl', compress=3)

print("تم تدريب وحفظ النموذج بنجاح!")
