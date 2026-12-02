
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import base64
import plotly.graph_objects as go

from pathlib import Path
from html import escape

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="HeartCare | ML Health Analytics",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"

# ==========================================
# 2. HTML RENDERING FUNCTION
# ==========================================

def render_html(content, target=st):

    clean_html = "\n".join(
        line.strip()
        for line in content.splitlines()
        if line.strip()
    )

    target.markdown(
        clean_html,
        unsafe_allow_html=True
    )


# ==========================================
# 3. IMAGE FUNCTIONS
# ==========================================

@st.cache_data
def image_to_base64(image_path):

    path = Path(image_path)

    if path.exists():

        return base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

    return ""


def show_image(filename, target=st, width=None):

    image_path = IMAGE_DIR / filename

    if image_path.exists():

        if width is None:

            target.image(
                str(image_path),
                use_container_width=True
            )

        else:

            target.image(
                str(image_path),
                width=width
            )


background_image = image_to_base64(
    str(IMAGE_DIR / "background.png")
)

banner_image = image_to_base64(
    str(IMAGE_DIR / "heart_banner.png")
)

logo_image = image_to_base64(
    str(IMAGE_DIR / "logo.png")
)

# ==========================================
# 4. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Main application */

.stApp {
    background-color: #F0F5F8;
    color: #18334B;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #102B40;
}

[data-testid="stSidebar"] :is(
    p, span, label, h1, h2, h3, small
) {
    color: #DCE9F1;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 5px;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 10px 8px;
    border-radius: 9px;
    width: 100%;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #21445B;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #137C80;
}

/* Sidebar branding */

.brand-container {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 15px;
}

.brand-logo {
    width: 55px;
    height: 55px;
    object-fit: contain;
    background: white;
    padding: 5px;
    border-radius: 12px;
}

.brand {
    font-size: 29px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -1px;
}

.brand-sub {
    color: #A4BAC9;
    font-size: 10px;
    letter-spacing: 1.5px;
}

.nav-label {
    color: #A4BAC9;
    font-size: 11px;
    letter-spacing: 1.8px;
    margin-top: 20px;
    margin-bottom: 12px;
}

.model-tag {
    background: #1B3C52;
    padding: 16px;
    border-radius: 12px;
    color: white;
    font-size: 13px;
    line-height: 1.9;
}

/* Breadcrumb */

.breadcrumb {
    color: #64788B;
    font-size: 13px;
    margin-bottom: 18px;
}

/* Hero banner */

.hero {
    background: linear-gradient(
        120deg,
        #102B40,
        #087E83
    );

    background-position: center;
    background-size: cover;

    border-radius: 22px;
    padding: 45px 35px;
    min-height: 280px;
    margin-bottom: 25px;
    display: flex;
    align-items: center;
    box-shadow: 0 8px 25px rgba(16,43,64,0.12);
}

.hero-content {
    max-width: 580px;
}

.hero h2 {
    color: white;
    font-size: clamp(28px, 4vw, 46px);
    font-weight: 800;
    line-height: 1.2;
    margin: 15px 0;
}

.hero p {
    color: #D3EBEF;
    font-size: 16px;
    line-height: 1.8;
}

.eyebrow {
    color: #BCE5E6;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 600;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.13);
    color: white;
    border: 1px solid rgba(255,255,255,0.25);
    padding: 8px 14px;
    border-radius: 20px;
    font-size: 12px;
    margin-top: 10px;
}

/* Metric cards */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DFE8ED;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 4px 15px rgba(16,43,64,0.05);
}

[data-testid="stMetricValue"] {
    color: #124C65;
    font-size: clamp(17px, 2vw, 30px);
    font-weight: 700;
}

[data-testid="stMetricLabel"] {
    color: #64788B;
}

/* Forms and graphs */

[data-testid="stForm"],
[data-testid="stPlotlyChart"] {
    background: white;
    padding: 22px;
    border: 1px solid #DFE8ED;
    border-radius: 18px;
    box-shadow: 0 4px 16px rgba(16,43,64,0.04);
}

/* Input fields */

[data-testid="stNumberInput"] input {
    background: #F8FAFC;
    color: #18334B;
}

[data-baseweb="select"] > div {
    background: #F8FAFC;
    border-radius: 8px;
}

/* Buttons */

[data-testid="stButton"] button,
[data-testid="stFormSubmitButton"] button,
[data-testid="stDownloadButton"] button {
    background: #087E83;
    color: white;
    border: none;
    border-radius: 10px;
    min-height: 46px;
    font-weight: 650;
}

[data-testid="stButton"] button:hover,
[data-testid="stFormSubmitButton"] button:hover,
[data-testid="stDownloadButton"] button:hover {
    background: #126568;
    color: white;
}

/* Information cards */

.info-card {
    background: white;
    border: 1px solid #DFE8ED;
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 12px;
    min-height: 155px;
    box-shadow: 0 4px 16px rgba(16,43,64,0.04);
}

.info-card h3 {
    color: #124C65;
    margin-top: 0;
}

.info-card p {
    color: #64788B;
    line-height: 1.7;
}

[data-testid="stImage"] img {
    border-radius: 14px;
}

/* Prediction cards */

.result-positive {
    background: #FFF1F2;
    border: 1px solid #FECDD3;
    border-left: 6px solid #DC2626;
    border-radius: 16px;
    padding: 25px;
    margin: 20px 0;
}

.result-positive h2 {
    color: #B91C1C;
}

.result-negative {
    background: #ECFDF5;
    border: 1px solid #A7F3D0;
    border-left: 6px solid #059669;
    border-radius: 16px;
    padding: 25px;
    margin: 20px 0;
}

.result-negative h2 {
    color: #047857;
}

.result-positive p,
.result-negative p {
    color: #475569;
    line-height: 1.7;
}

/* Footer */

.footer {
    text-align: center;
    color: #64788B;
    font-size: 12px;
    line-height: 2;
    padding: 25px 0;
}

/* Mobile responsiveness */

@media (max-width: 768px) {

    .hero {
        padding: 25px 20px;
        min-height: 230px;
    }

    .hero h2 {
        font-size: 28px;
    }

    .hero p {
        font-size: 14px;
    }

    [data-testid="stMetric"] {
        padding: 12px;
    }
}

</style>
""", unsafe_allow_html=True)


# Load external CSS if available

css_file = BASE_DIR / "style.css"

if css_file.exists():

    st.markdown(
        f"<style>{css_file.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True
    )


# Apply background image

if background_image:

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image:
                linear-gradient(
                    rgba(240,245,248,0.88),
                    rgba(240,245,248,0.88)
                ),
                url("data:image/png;base64,{background_image}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )


# Apply hero banner image

if banner_image:

    st.markdown(
        f"""
        <style>
        .hero {{
            background-image:
                linear-gradient(
                    90deg,
                    rgba(16,43,64,0.98) 0%,
                    rgba(16,43,64,0.82) 45%,
                    rgba(16,43,64,0.12) 100%
                ),
                url("data:image/png;base64,{banner_image}");
            background-size: cover;
            background-position: center right;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# ==========================================
# 5. LOAD TRAINED MODEL
# ==========================================

@st.cache_resource
def load_model():

    return joblib.load(
        BASE_DIR / "heart_disease_model.pkl"
    )


try:

    model = load_model()

except FileNotFoundError:

    st.error(
        "Model file not found. Run save_model.py first."
    )

    st.stop()

except Exception as error:

    st.error(f"Unable to load the model: {error}")

    st.stop()


if not hasattr(model, "predict_proba"):

    st.error(
        "Probability estimation is not enabled. "
        "Set probability=True in SVC and run save_model.py."
    )

    st.stop()


if set(model.classes_) != {0, 1}:

    st.error(
        "The trained model must contain target classes 0 and 1."
    )

    st.stop()

# ==========================================
# 6. LOAD MODEL EVALUATION METRICS
# ==========================================

try:

    with open(
        BASE_DIR / "model_metrics.json",
        "r",
        encoding="utf-8"
    ) as file:

        metrics = json.load(file)

    required_metrics = [
        "cv_accuracy",
        "test_accuracy",
        "precision",
        "recall",
        "f1_score",
        "confusion_matrix"
    ]

    for metric_name in required_metrics:

        if metric_name not in metrics:

            raise ValueError(
                f"Missing metric: {metric_name}"
            )

    for metric_name in required_metrics[:-1]:

        metrics[metric_name] = float(
            metrics[metric_name]
        )

        if not 0 <= metrics[metric_name] <= 100:

            raise ValueError(
                f"Invalid percentage: {metric_name}"
            )

    cm = np.asarray(
        metrics["confusion_matrix"]
    )

    if cm.shape != (2, 2):

        raise ValueError(
            "Confusion matrix must have a 2 x 2 shape."
        )

    if not np.all(np.isfinite(cm)) or np.any(cm < 0):

        raise ValueError(
            "Invalid confusion matrix values."
        )

    if not np.all(cm == cm.astype(int)):

        raise ValueError(
            "Confusion matrix must contain integer counts."
        )

    tn, fp, fn, tp = map(
        int,
        cm.ravel()
    )

except FileNotFoundError:

    st.error(
        "Model metrics file not found. "
        "Run model_evaluation.py first."
    )

    st.stop()

except Exception as error:

    st.error(
        f"Unable to load model metrics: {error}"
    )

    st.stop()

# ==========================================
# 7. FEATURE NAMES
# ==========================================

feature_names = {

    "age": "Age (Years)",

    "sex": "Sex",

    "cp": "Chest Pain Type",

    "trestbps":
        "Resting Blood Pressure (Millimeters of Mercury)",

    "chol":
        "Serum Cholesterol (Milligrams per Deciliter)",

    "fbs":
        "Fasting Blood Sugar Above 120 Milligrams per Deciliter",

    "restecg":
        "Resting Electrocardiogram",

    "thalach":
        "Maximum Heart Rate Achieved (Beats per Minute)",

    "exang":
        "Exercise-Induced Angina",

    "oldpeak":
        "Exercise-Induced ST Segment Depression",

    "slope":
        "Peak Exercise ST Segment Slope",

    "ca":
        "Number of Major Vessels Colored by Fluoroscopy",

    "thal":
        "Thallium Stress Test Result"
}

sex_labels = {
    0: "Female",
    1: "Male"
}

yes_no_labels = {
    0: "No",
    1: "Yes"
}

# ==========================================
# 8. SESSION STATE
# ==========================================

if "heart_prediction" not in st.session_state:

    st.session_state["heart_prediction"] = None

if "navigation" not in st.session_state:

    st.session_state["navigation"] = "Overview"

# ==========================================
# 9. COLOR CONFIGURATION
# ==========================================

NAVY = "#102B40"
TEAL = "#087E83"
BLUE = "#2563EB"
RED = "#EF4444"
GREEN = "#10B981"
PURPLE = "#8B5CF6"
ORANGE = "#F59E0B"

# ==========================================
# 10. COMMON FUNCTIONS
# ==========================================

def change_page(page_name):

    st.session_state["navigation"] = page_name


def navigation_button(label, destination, key):

    st.button(
        label,
        use_container_width=True,
        on_click=change_page,
        args=(destination,),
        key=key
    )


def show_metrics(items):

    columns = st.columns(len(items))

    for column, (label, value) in zip(columns, items):

        column.metric(label, value)


def info_card(title, description):

    render_html(f"""
    <div class="info-card">
        <h3>{escape(title)}</h3>
        <p>{escape(description)}</p>
    </div>
    """)


def show_chart(fig, height=550):

    fig.update_layout(

        template="plotly_white",

        height=height,

        paper_bgcolor="#FFFFFF",

        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Arial",
            color="#18334B",
            size=13
        ),

        title_font=dict(
            size=21,
            color="#124C65"
        ),

        margin=dict(
            l=45,
            r=35,
            t=75,
            b=65
        ),

        hoverlabel=dict(
            bgcolor=NAVY,
            font_color="#FFFFFF"
        )
    )

    st.plotly_chart(

        fig,

        use_container_width=True,

        config={
            "displaylogo": False,
            "responsive": True
        }
    )


def show_prediction_card(prediction):

    if prediction == 1:

        render_html("""
        <div class="result-positive">
            <h2>Heart Disease Class (1)</h2>
            <p>
                The machine learning model classified
                the entered record into the heart
                disease category.
            </p>
            <p>
                This is a model prediction,
                not a confirmed medical diagnosis.
            </p>
        </div>
        """)

    else:

        render_html("""
        <div class="result-negative">
            <h2>No Heart Disease Class (0)</h2>
            <p>
                The machine learning model classified
                the entered record into the no heart
                disease category.
            </p>
            <p>
                This result cannot rule out heart disease.
            </p>
        </div>
        """)


def show_probability_metrics(saved):

    show_metrics([

        (
            "Heart Disease Probability",
            f"{saved['heart_disease']:.2f}%"
        ),

        (
            "No Heart Disease Probability",
            f"{saved['no_disease']:.2f}%"
        ),

        (
            "Predicted Class Probability",
            f"{saved['prediction_probability']:.2f}%"
        )
    ])


def show_model_metrics():

    show_metrics([

        (
            "Test Accuracy",
            f"{metrics['test_accuracy']:.2f}%"
        ),

        (
            "Precision",
            f"{metrics['precision']:.2f}%"
        ),

        (
            "Recall (Sensitivity)",
            f"{metrics['recall']:.2f}%"
        ),

        (
            "F1 Score",
            f"{metrics['f1_score']:.2f}%"
        )
    ])


def get_prediction():

    saved = st.session_state["heart_prediction"]

    if saved is None:

        st.info(
            "No prediction is available. "
            "Complete the patient assessment first."
        )

        navigation_button(
            "Start Patient Assessment",
            "Patient Information",
            "start_assessment"
        )

        st.stop()

    return saved


def check_agreement(saved):

    if saved["prediction"] != saved["probability_class"]:

        st.warning(
            "The predicted class and highest estimated "
            "probability disagree. Interpret with caution."
        )

        return "Disagree"

    else:

        st.info(
            "The predicted class agrees with the highest "
            "estimated probability. This does not establish "
            "prediction correctness."
        )

        return "Agree"


def create_bar_chart(
    labels,
    values,
    colors,
    title,
    y_title="Percentage (%)"
):

    fig = go.Figure(

        data=[go.Bar(

            x=labels,

            y=values,

            marker=dict(
                color=colors
            ),

            text=[
                f"{value:.2f}%"
                for value in values
            ],

            textposition="auto",

            hovertemplate=(
                "%{x}: %{y:.2f}%"
                "<extra></extra>"
            )
        )]
    )

    fig.update_layout(

        title=title,

        yaxis=dict(
            range=[0, 100],
            title=y_title,
            gridcolor="#E5EDF2"
        ),

        showlegend=False,

        bargap=0.45
    )

    return fig


def create_donut_chart(
    labels,
    values,
    colors,
    title,
    center_text,
    textinfo="label+percent"
):

    fig = go.Figure(

        data=[go.Pie(

            labels=labels,

            values=values,

            hole=0.72,

            sort=False,

            marker=dict(
                colors=colors,
                line=dict(
                    color="#FFFFFF",
                    width=4
                )
            ),

            textinfo=textinfo
        )]
    )

    fig.update_layout(

        title=title,

        annotations=[dict(

            text=center_text,

            x=0.5,

            y=0.5,

            font_size=22,

            showarrow=False
        )],

        legend=dict(
            orientation="h",
            y=-0.1
        )
    )

    return fig

# ==========================================
# 11. SIDEBAR NAVIGATION
# ==========================================

logo_html = ""

if logo_image:

    logo_html = (
        f'<img class="brand-logo" '
        f'src="data:image/png;base64,{logo_image}">'
    )

render_html(f"""
<div class="brand-container">
    {logo_html}
    <div>
        <div class="brand">HeartCare</div>
        <div class="brand-sub">ML HEALTH ANALYTICS</div>
    </div>
</div>
<div class="nav-label">WORKSPACE</div>
""", target=st.sidebar)


pages = [

    "Overview",

    "Patient Information",

    "User Input Information",

    "Prediction Result",

    "Probability Distribution",

    "Probability Comparison",

    "Prediction vs Model Accuracy",

    "Model Performance Evaluation",

    "Confusion Matrix",

    "Correct vs Incorrect Predictions",

    "Final Prediction Summary"
]

page_icons = {

    "Overview": "⌂",

    "Patient Information": "✚",

    "User Input Information": "▤",

    "Prediction Result": "✓",

    "Probability Distribution": "◉",

    "Probability Comparison": "▥",

    "Prediction vs Model Accuracy": "↗",

    "Model Performance Evaluation": "▧",

    "Confusion Matrix": "▦",

    "Correct vs Incorrect Predictions": "◔",

    "Final Prediction Summary": "▣"
}


if st.session_state["navigation"] not in pages:

    st.session_state["navigation"] = "Overview"


page = st.sidebar.radio(

    "Navigation",

    pages,

    key="navigation",

    format_func=lambda name: (
        f"{page_icons[name]}  {name}"
    ),

    label_visibility="collapsed"
)

st.sidebar.divider()

render_html("""
<div class="nav-label">ACTIVE MODEL</div>
<div class="model-tag">
    <b>● Support Vector Machine</b><br>
    Linear Kernel<br>
    Regularization: C = 0.1<br>
    Probability Estimation Enabled
</div>
""", target=st.sidebar)

render_html("""
<div class="nav-label">PROJECT INFORMATION</div>
""", target=st.sidebar)


with st.sidebar.expander("Dataset Information"):

    st.write("Original Records: 303")
    st.write("Cleaned Records: 302")
    st.write("Training Records: 241")
    st.write("Testing Records: 61")
    st.write("Input Features: 13")
    st.write("Target Classes: 2")


with st.sidebar.expander("Model Performance"):

    st.write(
        f"CV Accuracy: {metrics['cv_accuracy']:.2f}%"
    )

    st.write(
        f"Test Accuracy: {metrics['test_accuracy']:.2f}%"
    )

    st.write(
        f"Precision: {metrics['precision']:.2f}%"
    )

    st.write(
        f"Recall: {metrics['recall']:.2f}%"
    )

    st.write(
        f"F1 Score: {metrics['f1_score']:.2f}%"
    )


with st.sidebar.expander("Technologies Used"):

    st.write(
        "Python, Pandas, NumPy, Scikit-learn, "
        "Streamlit, Plotly, Joblib, HTML, CSS and JSON"
    )


st.sidebar.divider()

st.sidebar.caption(
    "HeartCare | Machine Learning Project"
)

# ==========================================
# 12. BREADCRUMB
# ==========================================

render_html(f"""
<div class="breadcrumb">
    HeartCare &nbsp; / &nbsp; {escape(page)}
</div>
""")

# ==========================================
# 13. OVERVIEW PAGE
# ==========================================

if page == "Overview":

    render_html("""
    <div class="hero">
        <div class="hero-content">
            <div class="eyebrow">
                INTELLIGENT HEALTHCARE ANALYTICS
            </div>
            <h2>Heart health insights</h2>
            <p>
                Explore patient information and machine
                learning predictions in one unified dashboard.
                Powered by a trained Support Vector Machine
                classification model.
            </p>
            <div class="hero-tag">
                Machine Learning | Healthcare Analytics
            </div>
        </div>
    </div>
    """)

    show_metrics([

        (
            "Cross-Validation Accuracy",
            f"{metrics['cv_accuracy']:.2f}%"
        ),

        (
            "Model Test Accuracy",
            f"{metrics['test_accuracy']:.2f}%"
        ),

        (
            "Input Features",
            "13"
        ),

        (
            "Training Records",
            "241"
        )
    ])

    st.markdown("### Your healthcare analytics workspace")

    left, right = st.columns(2)

    with left:

        show_image("patient_assessment.png")

        info_card(
            "✚ Patient Assessment",
            "Enter 13 patient features including age, "
            "blood pressure, cholesterol, heart rate "
            "and other recorded medical information."
        )

        navigation_button(
            "Start Patient Assessment →",
            "Patient Information",
            "overview_assessment"
        )

    with right:

        show_image("model_analytics.png")

        info_card(
            "▥ Model Analytics",
            "Explore model accuracy, precision, recall, "
            "F1 score, confusion matrix and interactive "
            "evaluation graphs."
        )

        navigation_button(
            "Explore Model Performance →",
            "Model Performance Evaluation",
            "overview_performance"
        )

    st.markdown("### How HeartCare works")

    step1, step2, step3 = st.columns(3)

    with step1:

        info_card(
            "01. Enter Information",
            "Provide the 13 required patient input features."
        )

    with step2:

        info_card(
            "02. Analyze",
            "The trained Support Vector Machine processes "
            "the inputs and predicts a class."
        )

    with step3:

        info_card(
            "03. View Results",
            "Explore prediction probabilities, interactive "
            "graphs and the final summary."
        )

    st.info(
        "HeartCare is an educational machine learning "
        "prototype and is not a medical diagnostic tool."
    )

# ==========================================
# 14. PATIENT INFORMATION
# ==========================================

elif page == "Patient Information":

    left, right = st.columns([3, 1])

    with left:

        st.title("Patient Assessment")

        st.write(
            "Enter patient information to generate "
            "a machine learning prediction."
        )

    with right:

        show_image("patient_assessment.png")

    show_metrics([

        ("Selected Model", "SVM"),

        (
            "CV Accuracy",
            f"{metrics['cv_accuracy']:.2f}%"
        ),

        ("Input Features", "13")
    ])

    previous = st.session_state["heart_prediction"]

    defaults = (

        previous["input_data"].iloc[0].to_dict()

        if previous is not None

        else {}
    )

    with st.form("prediction_form"):

        # Personal Information

        st.subheader("01. Personal Information")

        col1, col2 = st.columns(2)

        with col1:

            age = st.number_input(

                feature_names["age"],

                min_value=29,

                max_value=77,

                value=int(
                    defaults.get("age", 50)
                )
            )

        with col2:

            sex = st.selectbox(

                feature_names["sex"],

                [0, 1],

                index=int(
                    defaults.get("sex", 0)
                ),

                format_func=lambda x: sex_labels[x]
            )

        st.divider()

        # Clinical Information

        st.subheader("02. Clinical Information")

        col1, col2, col3 = st.columns(3)

        with col1:

            cp = st.selectbox(

                feature_names["cp"],

                [0, 1, 2, 3],

                index=int(
                    defaults.get("cp", 0)
                ),

                help="Chest pain category code from the dataset."
            )

            trestbps = st.number_input(

                feature_names["trestbps"],

                min_value=94,

                max_value=200,

                value=int(
                    defaults.get("trestbps", 120)
                )
            )

        with col2:

            chol = st.number_input(

                feature_names["chol"],

                min_value=126,

                max_value=564,

                value=int(
                    defaults.get("chol", 200)
                )
            )

            fbs = st.selectbox(

                feature_names["fbs"],

                [0, 1],

                index=int(
                    defaults.get("fbs", 0)
                ),

                format_func=lambda x: yes_no_labels[x]
            )

        with col3:

            restecg = st.selectbox(

                feature_names["restecg"],

                [0, 1, 2],

                index=int(
                    defaults.get("restecg", 0)
                )
            )

            thalach = st.number_input(

                feature_names["thalach"],

                min_value=71,

                max_value=202,

                value=int(
                    defaults.get("thalach", 150)
                )
            )

        st.divider()

        # Cardiac Test Information

        st.subheader("03. Cardiac Test Information")

        col1, col2, col3 = st.columns(3)

        with col1:

            exang = st.selectbox(

                feature_names["exang"],

                [0, 1],

                index=int(
                    defaults.get("exang", 0)
                ),

                format_func=lambda x: yes_no_labels[x]
            )

            oldpeak = st.number_input(

                feature_names["oldpeak"],

                min_value=0.0,

                max_value=6.2,

                value=float(
                    defaults.get("oldpeak", 1.0)
                ),

                step=0.1
            )

        with col2:

            slope = st.selectbox(

                feature_names["slope"],

                [0, 1, 2],

                index=int(
                    defaults.get("slope", 0)
                )
            )

            ca = st.selectbox(

                feature_names["ca"],

                [0, 1, 2, 3, 4],

                index=int(
                    defaults.get("ca", 0)
                ),

                help="Dataset category code. Code 4 requires verification."
            )

        with col3:

            thal = st.selectbox(

                feature_names["thal"],

                [0, 1, 2, 3],

                index=int(
                    defaults.get("thal", 0)
                )
            )

        st.caption(
            "Input ranges are based on the existing dataset. "
            "Category codes and Male/Female mappings require "
            "verification against the original documentation."
        )

        submitted = st.form_submit_button(

            "Analyze Patient Information →",

            use_container_width=True
        )

    # Generate Prediction

    if submitted:

        st.session_state["heart_prediction"] = None

        input_data = pd.DataFrame([{

            "age": age,

            "sex": sex,

            "cp": cp,

            "trestbps": trestbps,

            "chol": chol,

            "fbs": fbs,

            "restecg": restecg,

            "thalach": thalach,

            "exang": exang,

            "oldpeak": oldpeak,

            "slope": slope,

            "ca": ca,

            "thal": thal
        }])

        try:

            with st.spinner(
                "Analyzing patient information..."
            ):

                prediction = int(
                    model.predict(input_data)[0]
                )

                probabilities = model.predict_proba(
                    input_data
                )[0]

                class_probabilities = dict(
                    zip(
                        model.classes_,
                        probabilities
                    )
                )

                no_disease = float(
                    class_probabilities[0] * 100
                )

                heart_disease = float(
                    class_probabilities[1] * 100
                )

                prediction_probability = float(
                    class_probabilities[prediction] * 100
                )

                probability_class = int(

                    max(
                        class_probabilities,
                        key=class_probabilities.get
                    )
                )

                st.session_state["heart_prediction"] = {

                    "input_data": input_data,

                    "prediction": prediction,

                    "no_disease": no_disease,

                    "heart_disease": heart_disease,

                    "prediction_probability":
                        prediction_probability,

                    "probability_class":
                        probability_class
                }

            st.success(
                "Patient analysis completed successfully!"
            )

        except Exception as error:

            st.error(
                f"Prediction failed: {error}"
            )

    saved = st.session_state["heart_prediction"]

    if saved is not None:

        show_prediction_card(
            saved["prediction"]
        )

        show_probability_metrics(saved)

        if saved["prediction"] != saved["probability_class"]:

            st.warning(
                "The predicted class and probability "
                "estimates disagree."
            )

        navigation_button(
            "View Complete Prediction Result →",
            "Prediction Result",
            "assessment_result"
        )

# ==========================================
# 15. USER INPUT INFORMATION
# ==========================================

elif page == "User Input Information":

    saved = get_prediction()

    st.title("User Input Information")

    st.caption(
        "Review the information submitted to the model."
    )

    display_data = saved["input_data"].copy()

    display_data["sex"] = (
        display_data["sex"].map(sex_labels)
    )

    display_data["fbs"] = (
        display_data["fbs"].map(yes_no_labels)
    )

    display_data["exang"] = (
        display_data["exang"].map(yes_no_labels)
    )

    display_data = display_data.rename(
        columns=feature_names
    )

    input_display = (
        display_data.astype(str).T.reset_index()
    )

    input_display.columns = [

        "Patient Feature",

        "Entered Value"
    ]

    st.dataframe(

        input_display,

        use_container_width=True,

        hide_index=True,

        height=500
    )

    navigation_button(
        "Edit Patient Information",
        "Patient Information",
        "edit_patient"
    )

# ==========================================
# 16. PREDICTION RESULT
# ==========================================

elif page == "Prediction Result":

    saved = get_prediction()

    st.title("Prediction Result")

    st.caption(
        "Machine learning classification and "
        "estimated class probabilities."
    )

    show_prediction_card(
        saved["prediction"]
    )

    show_probability_metrics(saved)

    st.divider()

    st.subheader("Probability Analysis")

    st.write(
        f"Heart Disease: {saved['heart_disease']:.2f}%"
    )

    st.progress(
        float(saved["heart_disease"] / 100)
    )

    st.write(
        f"No Heart Disease: {saved['no_disease']:.2f}%"
    )

    st.progress(
        float(saved["no_disease"] / 100)
    )

    check_agreement(saved)

    st.caption(
        "These are model-estimated class probabilities, "
        "not clinically validated medical risk percentages."
    )

    col1, col2 = st.columns(2)

    with col1:

        navigation_button(
            "View Probability Distribution →",
            "Probability Distribution",
            "result_distribution"
        )

    with col2:

        navigation_button(
            "View Final Summary →",
            "Final Prediction Summary",
            "result_summary"
        )

# ==========================================
# 17. PROBABILITY DISTRIBUTION
# GRAPH 1 - DONUT CHART
# ==========================================

elif page == "Probability Distribution":

    saved = get_prediction()

    st.title("Probability Distribution")

    st.caption(
        "Visual representation of the two "
        "predicted class probabilities."
    )

    show_probability_metrics(saved)

    fig1 = create_donut_chart(

        labels=[
            "Heart Disease",
            "No Heart Disease"
        ],

        values=[
            saved["heart_disease"],
            saved["no_disease"]
        ],

        colors=[
            RED,
            TEAL
        ],

        title="Prediction Probability Distribution",

        center_text=(
            f"<b>{saved['heart_disease']:.2f}%</b>"
            "<br>Heart Disease"
        )
    )

    show_chart(fig1)

    st.caption(
        "This chart displays model-estimated "
        "class probabilities."
    )

# ==========================================
# 18. PROBABILITY COMPARISON
# GRAPH 2 - BAR CHART
# ==========================================

elif page == "Probability Comparison":

    saved = get_prediction()

    st.title("Probability Comparison")

    st.caption(
        "Compare the estimated probabilities "
        "of both target classes."
    )

    show_probability_metrics(saved)

    fig2 = create_bar_chart(

        labels=[
            "Heart Disease",
            "No Heart Disease"
        ],

        values=[
            saved["heart_disease"],
            saved["no_disease"]
        ],

        colors=[
            RED,
            TEAL
        ],

        title="Heart Disease Probability Comparison",

        y_title="Probability (%)"
    )

    show_chart(fig2)

# ==========================================
# 19. PREDICTION VS MODEL ACCURACY
# GRAPH 3 - BAR CHART
# ==========================================

elif page == "Prediction vs Model Accuracy":

    saved = get_prediction()

    st.title("Prediction vs Model Accuracy")

    st.caption(
        "Compare prediction probability with "
        "overall model evaluation accuracy."
    )

    show_metrics([

        (
            "Predicted Class Probability",
            f"{saved['prediction_probability']:.2f}%"
        ),

        (
            "Cross-Validation Accuracy",
            f"{metrics['cv_accuracy']:.2f}%"
        ),

        (
            "Test Accuracy",
            f"{metrics['test_accuracy']:.2f}%"
        )
    ])

    fig3 = create_bar_chart(

        labels=[

            "Prediction Probability",

            "Cross-Validation Accuracy",

            "Test Accuracy"
        ],

        values=[

            saved["prediction_probability"],

            metrics["cv_accuracy"],

            metrics["test_accuracy"]
        ],

        colors=[
            TEAL,
            PURPLE,
            BLUE
        ],

        title="Prediction vs Model Performance"
    )

    show_chart(fig3)

    st.info(
        "Prediction probability applies to the entered "
        "record. Model accuracy measures performance "
        "across evaluation records. These percentages "
        "must not be combined to calculate individual "
        "prediction accuracy."
    )

# ==========================================
# 20. MODEL PERFORMANCE EVALUATION
# GRAPH 4 - BAR CHART
# ==========================================

elif page == "Model Performance Evaluation":

    left, right = st.columns([3, 1])

    with left:

        st.title("Model Performance Evaluation")

        st.write(
            "Evaluation results of the trained "
            "Support Vector Machine model."
        )

    with right:

        show_image("model_analytics.png")

    show_model_metrics()

    fig4 = create_bar_chart(

        labels=[

            "Test Accuracy",

            "Precision",

            "Recall (Sensitivity)",

            "F1 Score"
        ],

        values=[

            metrics["test_accuracy"],

            metrics["precision"],

            metrics["recall"],

            metrics["f1_score"]
        ],

        colors=[
            BLUE,
            TEAL,
            ORANGE,
            PURPLE
        ],

        title="Support Vector Machine Evaluation Metrics"
    )

    show_chart(fig4)

    with st.expander(
        "Understand Model Evaluation Metrics"
    ):

        st.markdown(
            "**Test Accuracy:** Percentage of correct "
            "predictions on the test dataset."
        )

        st.markdown(
            "**Precision:** Percentage of predicted "
            "positive cases that are actually positive."
        )

        st.markdown(
            "**Recall (Sensitivity):** Percentage of "
            "actual positive cases correctly identified."
        )

        st.markdown(
            "**F1 Score:** Harmonic mean of precision "
            "and recall."
        )

        st.markdown(
            "**Cross-Validation Accuracy:** Average "
            "validation accuracy during cross-validation."
        )

# ==========================================
# 21. CONFUSION MATRIX
# GRAPH 5 - HEATMAP
# ==========================================

elif page == "Confusion Matrix":

    st.title("Confusion Matrix")

    st.caption(
        "Compare actual target classes "
        "with model-predicted classes."
    )

    show_metrics([

        ("True Negative", tn),

        ("True Positive", tp),

        ("False Positive", fp),

        ("False Negative", fn)
    ])

    class_labels = [

        "No Heart Disease",

        "Heart Disease"
    ]

    fig5 = go.Figure(

        data=go.Heatmap(

            z=cm.tolist(),

            x=class_labels,

            y=class_labels,

            colorscale=[

                [0, "#E0F2F1"],

                [0.5, "#54B6B3"],

                [1, "#087E83"]
            ],

            colorbar=dict(
                title="Records"
            ),

            hovertemplate=(
                "Actual: %{y}<br>"
                "Predicted: %{x}<br>"
                "Records: %{z}"
                "<extra></extra>"
            )
        )
    )

    # Display values inside heatmap cells

    for row in range(2):

        for column in range(2):

            fig5.add_annotation(

                x=class_labels[column],

                y=class_labels[row],

                text=str(cm[row][column]),

                showarrow=False,

                font=dict(
                    size=24,
                    color=(
                        "#FFFFFF"
                        if cm.max() > 0
                        and cm[row][column] > cm.max() * 0.65
                        else "#102B40"
                    )
                )
            )

    fig5.update_layout(

        title="Support Vector Machine Confusion Matrix",

        xaxis_title="Predicted Class",

        yaxis_title="Actual Class"
    )

    fig5.update_yaxes(
        autorange="reversed"
    )

    show_chart(fig5)

    with st.expander(
        "Understand the Confusion Matrix"
    ):

        st.markdown(
            "**True Positive (TP):** Correctly "
            "predicted heart disease."
        )

        st.markdown(
            "**True Negative (TN):** Correctly "
            "predicted no heart disease."
        )

        st.markdown(
            "**False Positive (FP):** Predicted heart "
            "disease when the actual class was no heart disease."
        )

        st.markdown(
            "**False Negative (FN):** Predicted no heart "
            "disease when the actual class was heart disease."
        )

# ==========================================
# 22. CORRECT VS INCORRECT PREDICTIONS
# GRAPH 6 - DONUT CHART
# ==========================================

elif page == "Correct vs Incorrect Predictions":

    st.title("Prediction Accuracy Analysis")

    st.caption(
        "Distribution of correct and incorrect "
        "predictions on the test dataset."
    )

    correct_predictions = tp + tn

    incorrect_predictions = fp + fn

    total_predictions = (

        correct_predictions +

        incorrect_predictions
    )

    show_metrics([

        (
            "Total Test Records",
            total_predictions
        ),

        (
            "Correct Predictions",
            correct_predictions
        ),

        (
            "Incorrect Predictions",
            incorrect_predictions
        )
    ])

    if total_predictions > 0:

        matrix_accuracy = (
            correct_predictions / total_predictions
        ) * 100

        fig6 = create_donut_chart(

            labels=[

                "Correct Predictions",

                "Incorrect Predictions"
            ],

            values=[

                correct_predictions,

                incorrect_predictions
            ],

            colors=[
                TEAL,
                RED
            ],

            title="Correct vs Incorrect Test Predictions",

            center_text=(
                f"<b>{matrix_accuracy:.2f}%</b>"
                "<br>Test Accuracy"
            ),

            textinfo="label+value+percent"
        )

        show_chart(fig6)

        if abs(
            matrix_accuracy - metrics["test_accuracy"]
        ) > 0.02:

            st.warning(
                "The saved test accuracy and confusion "
                "matrix accuracy differ. Run model_evaluation.py "
                "to refresh the metrics."
            )

    else:

        st.warning(
            "The confusion matrix contains no test records."
        )

    st.write(
        f"Correct predictions: "
        f"{correct_predictions} out of {total_predictions}"
    )

    st.write(
        f"Incorrect predictions: "
        f"{incorrect_predictions} out of {total_predictions}"
    )

# ==========================================
# 23. FINAL PREDICTION SUMMARY
# ==========================================

elif page == "Final Prediction Summary":

    saved = get_prediction()

    st.title("Final Prediction Report")

    st.caption(
        "Complete summary of patient prediction "
        "and model performance."
    )

    show_prediction_card(
        saved["prediction"]
    )

    show_probability_metrics(saved)

    st.divider()

    st.subheader("Model Performance Summary")

    show_model_metrics()

    st.divider()

    st.subheader("Prediction Agreement Check")

    agreement = check_agreement(saved)

    prediction_label = (

        "Heart Disease Class (1)"

        if saved["prediction"] == 1

        else "No Heart Disease Class (0)"
    )

    result_data = pd.DataFrame({

        "Parameter": [

            "Selected Algorithm",

            "Predicted Class",

            "Heart Disease Probability",

            "No Heart Disease Probability",

            "Predicted Class Probability",

            "Cross-Validation Accuracy",

            "Test Accuracy",

            "Precision",

            "Recall (Sensitivity)",

            "F1 Score",

            "Prediction and Probability Agreement",

            "Individual Prediction Correctness"
        ],

        "Result": [

            "Support Vector Machine",

            prediction_label,

            f"{saved['heart_disease']:.2f}%",

            f"{saved['no_disease']:.2f}%",

            f"{saved['prediction_probability']:.2f}%",

            f"{metrics['cv_accuracy']:.2f}%",

            f"{metrics['test_accuracy']:.2f}%",

            f"{metrics['precision']:.2f}%",

            f"{metrics['recall']:.2f}%",

            f"{metrics['f1_score']:.2f}%",

            agreement,

            "Unknown without verified actual outcome"
        ]
    })

    st.subheader("Complete Prediction Summary")

    st.dataframe(

        result_data,

        use_container_width=True,

        hide_index=True,

        height=470
    )

    csv_report = result_data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(

        label="Download Prediction Report (CSV)",

        data=csv_report,

        file_name="HeartCare_Prediction_Report.csv",

        mime="text/csv",

        use_container_width=True
    )

    st.warning(
        "These results are generated by an educational "
        "machine learning model. They cannot confirm "
        "or rule out heart disease."
    )

    navigation_button(
        "Return to Patient Assessment",
        "Patient Information",
        "summary_return"
    )

# ==========================================
# 24. FOOTER
# ==========================================

st.divider()

render_html("""
<div class="footer">
    <b>HeartCare — ML Health Analytics</b>
    <br>
    Powered by Support Vector Machine and Streamlit
    <br>
    Educational Machine Learning Project |
    Not a Medical Diagnostic Tool
</div>
""")
