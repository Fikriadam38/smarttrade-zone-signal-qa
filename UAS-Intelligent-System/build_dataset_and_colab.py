import json
import base64
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    classification_report,
    confusion_matrix,
)

BASE = Path(r'C:\Users\USER\.gemini\antigravity\scratch\SmartTradeZoneSignal\UAS-Intelligent-System')
CHARTS = BASE / 'charts'
BASE.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)

CSV_PATH = BASE / 'dataset_klasifikasi_sinyal_xauusd_m5_100.csv'
IPYNB_PATH = BASE / 'SmartTrade_Zone_Klasifikasi_100_Data_M5_Colab.ipynb'
METRICS_PATH = BASE / 'metrics_summary.json'


def generate_dataset_100(seed: int = 2026) -> pd.DataFrame:
    """Bangkitkan 100 observasi sinyal trading XAU/USD Timeframe M5 (5 Menit) berbasis SMC & Momentum."""
    rng = np.random.default_rng(seed)
    rows = []

    target_intents = (['BUY'] * 36) + (['SELL'] * 35) + (['WAIT'] * 29)
    rng.shuffle(target_intents)

    for idx, intent in enumerate(target_intents, start=1):
        sample_id = f"M5-{idx:03d}"

        if intent == 'BUY':
            trend = int(rng.choice([1, 0, -1], p=[0.74, 0.18, 0.08]))
            pola = int(rng.choice([2, 1, 0, -1], p=[0.50, 0.30, 0.14, 0.06]))
            jarak_pivot = round(float(rng.uniform(-3.0, 28.0)), 1)
            rsi = round(float(rng.uniform(46.0, 74.0)), 1)
            body_ratio = round(float(rng.uniform(0.38, 0.92)), 2)
            vol_spike = round(float(rng.uniform(0.85, 2.35)), 2)
            macro = int(rng.choice([-1, 0, 1], p=[0.55, 0.30, 0.15]))
            late_entry = round(float(rng.uniform(0.8, 10.5)), 1)
        elif intent == 'SELL':
            trend = int(rng.choice([-1, 0, 1], p=[0.74, 0.18, 0.08]))
            pola = int(rng.choice([-2, -1, 0, 1], p=[0.50, 0.30, 0.14, 0.06]))
            jarak_pivot = round(float(rng.uniform(-28.0, 3.0)), 1)
            rsi = round(float(rng.uniform(26.0, 54.0)), 1)
            body_ratio = round(float(rng.uniform(0.38, 0.92)), 2)
            vol_spike = round(float(rng.uniform(0.85, 2.35)), 2)
            macro = int(rng.choice([1, 0, -1], p=[0.55, 0.30, 0.15]))
            late_entry = round(float(rng.uniform(0.8, 10.5)), 1)
        else:
            reason = rng.choice(['sideways', 'late_entry', 'conflict'])
            if reason == 'sideways':
                trend = int(rng.choice([0, 1, -1], p=[0.70, 0.15, 0.15]))
                pola = int(rng.choice([-1, 0, 1], p=[0.20, 0.60, 0.20]))
                jarak_pivot = round(float(rng.uniform(-12.0, 12.0)), 1)
                rsi = round(float(rng.uniform(41.0, 59.0)), 1)
                body_ratio = round(float(rng.uniform(0.14, 0.54)), 2)
                vol_spike = round(float(rng.uniform(0.60, 1.35)), 2)
                macro = int(rng.choice([-1, 0, 1], p=[0.20, 0.60, 0.20]))
                late_entry = round(float(rng.uniform(2.5, 13.0)), 1)
            elif reason == 'late_entry':
                trend = int(rng.choice([-1, 1]))
                pola = 2 if trend == 1 else -2
                jarak_pivot = round(float(rng.uniform(12.0, 34.0)) * trend, 1)
                rsi = round(float(rng.uniform(65.0, 81.0) if trend == 1 else rng.uniform(19.0, 35.0)), 1)
                body_ratio = round(float(rng.uniform(0.32, 0.78)), 2)
                vol_spike = round(float(rng.uniform(0.80, 1.85)), 2)
                macro = int(rng.choice([-1, 0, 1]))
                late_entry = round(float(rng.uniform(9.8, 22.0)), 1)
            else:
                trend = int(rng.choice([-1, 1]))
                pola = int(rng.choice([-1, 0, 1]))
                jarak_pivot = round(float(rng.uniform(-16.0, 16.0)), 1)
                rsi = round(float(rng.uniform(40.0, 60.0)), 1)
                body_ratio = round(float(rng.uniform(0.20, 0.62)), 2)
                vol_spike = round(float(rng.uniform(0.70, 1.45)), 2)
                macro = 1 if trend == 1 else -1
                late_entry = round(float(rng.uniform(4.5, 15.0)), 1)

        # Aturan konfirmasi M5: late_entry >= 9.8 pips dengan body lemah cenderung WAIT
        label = intent
        if intent in ('BUY', 'SELL') and late_entry >= 9.8 and body_ratio < 0.62:
            label = 'WAIT'
        elif rng.random() < 0.08:
            if intent == 'WAIT' and body_ratio > 0.56 and late_entry < 9.0:
                label = 'BUY' if jarak_pivot > 0 else 'SELL'

        rows.append({
            'ID_Sampel': sample_id,
            'Trend_Struktur': trend,
            'Pola_SMC': pola,
            'Jarak_Pivot_Pips': jarak_pivot,
            'RSI_14': rsi,
            'Rasio_Body_Candle': body_ratio,
            'Rasio_Volume_Spike': vol_spike,
            'Sentimen_Makro_USD': macro,
            'Jarak_Entry_Pips': late_entry,
            'Label_Sinyal': label,
        })

    return pd.DataFrame(rows)


def save_fig_variants(draw_fn, filename_stem: str):
    """Render dua versi chart: light (untuk Paper Word/PDF) dan dark (untuk PPT & Colab)."""
    paths = {}
    for theme in ('light', 'dark'):
        if theme == 'dark':
            plt.style.use('dark_background')
            fig_bg = '#0F172A'
            ax_bg = '#1E293B'
            fg = '#F8FAFC'
            grid_c = '#334155'
        else:
            plt.style.use('default')
            fig_bg = '#FFFFFF'
            ax_bg = '#F8FAFC'
            fg = '#0F172A'
            grid_c = '#CBD5E1'

        fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=180)
        fig.patch.set_facecolor(fig_bg)
        ax.set_facecolor(ax_bg)
        draw_fn(fig, ax, theme, fg, grid_c)
        out = CHARTS / f"{filename_stem}_{theme}.png"
        fig.savefig(out, dpi=180, bbox_inches='tight', facecolor=fig_bg)
        plt.close(fig)
        paths[theme] = out
    return paths


def main():
    df = generate_dataset_100()
    df.to_csv(CSV_PATH, index=False)

    feature_cols = [
        'Trend_Struktur',
        'Pola_SMC',
        'Jarak_Pivot_Pips',
        'RSI_14',
        'Rasio_Body_Candle',
        'Rasio_Volume_Spike',
        'Sentimen_Makro_USD',
        'Jarak_Entry_Pips',
    ]
    class_order = ['BUY', 'SELL', 'WAIT']

    X = df[feature_cols]
    y = df['Label_Sinyal']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    models = {
        'Random Forest': RandomForestClassifier(
            n_estimators=200, max_depth=8, random_state=42
        ),
        'Decision Tree (CART)': DecisionTreeClassifier(
            criterion='entropy', max_depth=5, random_state=42
        ),
        'K-NN (k=7)': make_pipeline(
            StandardScaler(), KNeighborsClassifier(n_neighbors=7)
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    results = {}
    trained = {}

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        acc = float(accuracy_score(y_test, y_pred))
        prec, rec, f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average='weighted', zero_division=0
        )
        cv_scores = cross_val_score(model, X, y, cv=cv, scoring='accuracy')
        cm = confusion_matrix(y_test, y_pred, labels=class_order)
        report_txt = classification_report(y_test, y_pred, labels=class_order, digits=4)
        results[name] = {
            'test_accuracy': round(acc * 100, 2),
            'precision_weighted': round(float(prec) * 100, 2),
            'recall_weighted': round(float(rec) * 100, 2),
            'f1_weighted': round(float(f1) * 100, 2),
            'cv_mean_accuracy': round(float(cv_scores.mean()) * 100, 2),
            'cv_std_accuracy': round(float(cv_scores.std()) * 100, 2),
            'cv_folds': [round(float(s) * 100, 2) for s in cv_scores],
            'confusion_matrix': cm.tolist(),
            'classification_report': report_txt,
        }
        trained[name] = (model, y_pred)

    rf_model = trained['Random Forest'][0]
    feat_imp = pd.Series(rf_model.feature_importances_, index=feature_cols).sort_values(ascending=True)

    # Chart 1: Distribusi Kelas Dataset 100 Data
    counts = df['Label_Sinyal'].value_counts().reindex(class_order)

    def draw_dist(fig, ax, theme, fg, grid_c):
        cols = ['#10B981', '#EF4444', '#F59E0B']
        bars = ax.bar(counts.index, counts.values, color=cols, width=0.52, edgecolor=fg, linewidth=0.8)
        ax.set_title('Distribusi Kelas Dataset Sinyal XAU/USD Timeframe M5 (N = 100)', color=fg, fontweight='bold', pad=12)
        ax.set_ylabel('Jumlah Sampel', color=fg)
        ax.set_ylim(0, max(counts.values) + 10)
        ax.grid(axis='y', linestyle='--', alpha=0.4, color=grid_c)
        ax.tick_params(colors=fg)
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + 1.0, f'{int(h)} ({int(h)}%)',
                    ha='center', va='bottom', color=fg, fontweight='bold', fontsize=10)

    dist_paths = save_fig_variants(draw_dist, 'chart_distribusi_kelas')

    # Chart 2: Perbandingan Performa Model (Test Accuracy & 5-Fold CV)
    def draw_cmp(fig, ax, theme, fg, grid_c):
        names = list(results.keys())
        test_accs = [results[n]['test_accuracy'] for n in names]
        cv_accs = [results[n]['cv_mean_accuracy'] for n in names]
        f1s = [results[n]['f1_weighted'] for n in names]
        x = np.arange(len(names))
        w = 0.25
        b1 = ax.bar(x - w, test_accs, width=w, label='Test Accuracy (%)', color='#38BDF8')
        b2 = ax.bar(x, f1s, width=w, label='Weighted F1-Score (%)', color='#10B981')
        b3 = ax.bar(x + w, cv_accs, width=w, label='5-Fold CV Mean (%)', color='#F59E0B')
        ax.set_xticks(x)
        ax.set_xticklabels(names, color=fg, fontweight='bold')
        ax.set_ylim(0, 112)
        ax.set_ylabel('Skor (%)', color=fg)
        ax.set_title('Perbandingan Evaluasi Algoritma Klasifikasi (Split 80:20 & 5-Fold CV)', color=fg, fontweight='bold', pad=12)
        ax.grid(axis='y', linestyle='--', alpha=0.4, color=grid_c)
        ax.tick_params(colors=fg)
        ax.legend(framealpha=0.25, labelcolor=fg, loc='lower right')
        for bars in (b1, b2, b3):
            for b in bars:
                v = b.get_height()
                ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f'{v:.1f}%',
                        ha='center', va='bottom', color=fg, fontsize=8.5, fontweight='bold')

    cmp_paths = save_fig_variants(draw_cmp, 'chart_perbandingan_model')

    # Chart 3: Confusion Matrix Random Forest
    rf_cm = np.array(results['Random Forest']['confusion_matrix'])

    def draw_cm(fig, ax, theme, fg, grid_c):
        cmap = 'YlGnBu' if theme == 'light' else 'viridis'
        im = ax.imshow(rf_cm, cmap=cmap)
        ax.set_xticks(range(len(class_order)))
        ax.set_yticks(range(len(class_order)))
        ax.set_xticklabels(class_order, color=fg, fontweight='bold')
        ax.set_yticklabels(class_order, color=fg, fontweight='bold')
        ax.set_xlabel('Prediksi Model Random Forest', color=fg, fontweight='bold')
        ax.set_ylabel('Label Aktual', color=fg, fontweight='bold')
        ax.set_title('Confusion Matrix — Random Forest Classifier (20 Data Uji)', color=fg, fontweight='bold', pad=12)
        thresh = rf_cm.max() / 2.0
        for i in range(rf_cm.shape[0]):
            for j in range(rf_cm.shape[1]):
                val = rf_cm[i, j]
                txt_color = '#FFFFFF' if (theme == 'light' and val > thresh) or (theme == 'dark' and val <= thresh) else '#0F172A'
                ax.text(j, i, str(val), ha='center', va='center', color=txt_color, fontsize=14, fontweight='bold')
        cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.ax.yaxis.set_tick_params(color=fg)
        plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color=fg)

    cm_paths = save_fig_variants(draw_cm, 'chart_confusion_matrix')

    # Chart 4: Feature Importance Random Forest
    def draw_fi(fig, ax, theme, fg, grid_c):
        colors_fi = ['#64748B'] * (len(feat_imp) - 3) + ['#38BDF8', '#10B981', '#F59E0B']
        bars = ax.barh(feat_imp.index, feat_imp.values * 100, color=colors_fi, height=0.6)
        ax.set_xlabel('Kontribusi Fitur / Importance (%)', color=fg)
        ax.set_xlim(0, max(feat_imp.values * 100) + 7)
        ax.set_title('Tingkat Pengaruh Fitur (Feature Importance — Random Forest)', color=fg, fontweight='bold', pad=12)
        ax.grid(axis='x', linestyle='--', alpha=0.4, color=grid_c)
        ax.tick_params(colors=fg)
        for b in bars:
            w_val = b.get_width()
            ax.text(w_val + 0.6, b.get_y() + b.get_height() / 2, f'{w_val:.1f}%',
                    va='center', ha='left', color=fg, fontsize=9, fontweight='bold')

    fi_paths = save_fig_variants(draw_fi, 'chart_feature_importance')

    # Simpan ringkasan metrik
    summary = {
        'dataset_rows': int(len(df)),
        'dataset_features': feature_cols,
        'class_distribution': {k: int(v) for k, v in counts.items()},
        'train_size': int(len(X_train)),
        'test_size': int(len(X_test)),
        'models': results,
        'feature_importance_pct': {k: round(float(v) * 100, 2) for k, v in feat_imp.sort_values(ascending=False).items()},
        'sample_head': df.head(10).to_dict(orient='records'),
    }
    METRICS_PATH.write_text(json.dumps(summary, indent=2), encoding='utf-8')

    # Bangun Notebook Google Colab dengan output eksekusi & grafik tertanam
    def img_output(png_path: Path):
        b64 = base64.b64encode(png_path.read_bytes()).decode('ascii')
        return {
            'output_type': 'display_data',
            'data': {'image/png': b64, 'text/plain': ['<Figure>']},
            'metadata': {},
        }

    def txt_output(text: str):
        return {
            'output_type': 'stream',
            'name': 'stdout',
            'text': [line + '\n' for line in text.splitlines()],
        }

    csv_inline = CSV_PATH.read_text(encoding='utf-8').strip()

    cell1_code = (
        "import io\n"
        "import numpy as np\n"
        "import pandas as pd\n"
        "import matplotlib.pyplot as plt\n"
        "from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score\n"
        "from sklearn.preprocessing import StandardScaler\n"
        "from sklearn.pipeline import make_pipeline\n"
        "from sklearn.ensemble import RandomForestClassifier\n"
        "from sklearn.tree import DecisionTreeClassifier\n"
        "from sklearn.neighbors import KNeighborsClassifier\n"
        "from sklearn.metrics import accuracy_score, classification_report, confusion_matrix\n\n"
        "plt.rcParams['figure.dpi'] = 120\n"
        "print('Library Python & Scikit-Learn siap digunakan di Google Colab!')"
    )

    cell2_code = (
        "# Memuat 100 data klasifikasi sinyal XAU/USD Timeframe M5 (otomatis simpan/baca CSV agar 100% jalan di Google Colab)\n"
        "csv_data = \"\"\"\n" + csv_inline + "\n\"\"\"\n\n"
        "with open('dataset_klasifikasi_sinyal_xauusd_m5_100.csv', 'w', encoding='utf-8') as f:\n"
        "    f.write(csv_data.strip())\n\n"
        "df = pd.read_csv('dataset_klasifikasi_sinyal_xauusd_m5_100.csv')\n"
        "print(f'Ukuran dataset: {df.shape[0]} baris x {df.shape[1]} kolom')\n"
        "print('\\nDistribusi Label Sinyal:')\n"
        "print(df['Label_Sinyal'].value_counts())\n"
        "df.head(10)"
    )

    cell2_out = (
        f"Ukuran dataset: {df.shape[0]} baris x {df.shape[1]} kolom\n\n"
        "Distribusi Label Sinyal:\n"
        + counts.to_string()
    )

    cell3_code = (
        "# Visualisasi Distribusi 100 Data Klasifikasi\n"
        "order = ['BUY', 'SELL', 'WAIT']\n"
        "counts = df['Label_Sinyal'].value_counts().reindex(order)\n"
        "plt.figure(figsize=(6.5, 4))\n"
        "bars = plt.bar(counts.index, counts.values, color=['#10B981', '#EF4444', '#F59E0B'], width=0.5)\n"
        "plt.title('Distribusi Kelas Dataset Sinyal XAU/USD Timeframe M5 (N = 100)')\n"
        "plt.ylabel('Jumlah Sampel')\n"
        "plt.ylim(0, max(counts.values) + 8)\n"
        "for b in bars:\n"
        "    plt.text(b.get_x()+b.get_width()/2, b.get_height()+0.8, str(int(b.get_height())), ha='center', fontweight='bold')\n"
        "plt.grid(axis='y', linestyle='--', alpha=0.35)\n"
        "plt.show()"
    )

    cell4_code = (
        "# Split Fitur & Target (80 Data Latih : 20 Data Uji) + Pemodelan 3 Algoritma\n"
        "feature_cols = [\n"
        "    'Trend_Struktur', 'Pola_SMC', 'Jarak_Pivot_Pips', 'RSI_14',\n"
        "    'Rasio_Body_Candle', 'Rasio_Volume_Spike', 'Sentimen_Makro_USD', 'Jarak_Entry_Pips'\n"
        "]\n"
        "X = df[feature_cols]\n"
        "y = df['Label_Sinyal']\n\n"
        "X_train, X_test, y_train, y_test = train_test_split(\n"
        "    X, y, test_size=0.20, random_state=42, stratify=y\n"
        ")\n\n"
        "models = {\n"
        "    'Random Forest': RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42),\n"
        "    'Decision Tree (CART)': DecisionTreeClassifier(criterion='entropy', max_depth=5, random_state=42),\n"
        "    'K-NN (k=7)': make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=7))\n"
        "}\n\n"
        "cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)\n"
        "for name, model in models.items():\n"
        "    model.fit(X_train, y_train)\n"
        "    pred = model.predict(X_test)\n"
        "    acc = accuracy_score(y_test, pred) * 100\n"
        "    cv_acc = cross_val_score(model, X, y, cv=cv, scoring='accuracy').mean() * 100\n"
        "    print(f'=== {name} | Test Acc: {acc:.2f}% | 5-Fold CV: {cv_acc:.2f}% ===')\n"
        "    print(classification_report(y_test, pred, labels=['BUY', 'SELL', 'WAIT'], digits=4))"
    )

    cell4_out_parts = []
    for name in models:
        r = results[name]
        cell4_out_parts.append(
            f"=== {name} | Test Acc: {r['test_accuracy']:.2f}% | 5-Fold CV: {r['cv_mean_accuracy']:.2f}% ===\n"
            + r['classification_report']
        )
    cell4_out = '\n'.join(cell4_out_parts)

    cell5_code = (
        "# Visualisasi Evaluasi Akhir: Confusion Matrix & Feature Importance Random Forest\n"
        "rf = models['Random Forest']\n"
        "y_pred_rf = rf.predict(X_test)\n"
        "cm = confusion_matrix(y_test, y_pred_rf, labels=['BUY', 'SELL', 'WAIT'])\n\n"
        "fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))\n"
        "im = axes[0].imshow(cm, cmap='YlGnBu')\n"
        "axes[0].set_xticks(range(3)); axes[0].set_yticks(range(3))\n"
        "axes[0].set_xticklabels(['BUY', 'SELL', 'WAIT']); axes[0].set_yticklabels(['BUY', 'SELL', 'WAIT'])\n"
        "axes[0].set_title('Confusion Matrix — Random Forest')\n"
        "axes[0].set_xlabel('Prediksi'); axes[0].set_ylabel('Aktual')\n"
        "for i in range(3):\n"
        "    for j in range(3):\n"
        "        axes[0].text(j, i, cm[i, j], ha='center', va='center', fontsize=12, fontweight='bold')\n\n"
        "imp = pd.Series(rf.feature_importances_, index=feature_cols).sort_values()\n"
        "axes[1].barh(imp.index, imp.values * 100, color='#10B981')\n"
        "axes[1].set_title('Feature Importance (%) — Random Forest')\n"
        "axes[1].set_xlabel('Kontribusi (%)')\n"
        "plt.tight_layout()\n"
        "plt.show()"
    )

    cell6_code = (
        "# Simulasi Prediksi Sinyal Baru Secara Real-Time (Contoh Inferensi Sistem)\n"
        "sampel_baru = pd.DataFrame([{\n"
        "    'Trend_Struktur': 1,\n"
        "    'Pola_SMC': 2,\n"
        "    'Jarak_Pivot_Pips': 18.5,\n"
        "    'RSI_14': 62.4,\n"
        "    'Rasio_Body_Candle': 0.78,\n"
        "    'Rasio_Volume_Spike': 1.65,\n"
        "    'Sentimen_Makro_USD': -1,\n"
        "    'Jarak_Entry_Pips': 4.5\n"
        "}])\n"
        "prediksi = rf.predict(sampel_baru)[0]\n"
        "probabilitas = dict(zip(rf.classes_, np.round(rf.predict_proba(sampel_baru)[0] * 100, 2)))\n"
        "print('Prediksi Sinyal SmartTrade Zone:', prediksi)\n"
        "print('AI Confidence Score (%):', probabilitas)"
    )

    sample_new = pd.DataFrame([{
        'Trend_Struktur': 1, 'Pola_SMC': 2, 'Jarak_Pivot_Pips': 18.5, 'RSI_14': 62.4,
        'Rasio_Body_Candle': 0.78, 'Rasio_Volume_Spike': 1.65, 'Sentimen_Makro_USD': -1, 'Jarak_Entry_Pips': 4.5
    }])
    pred_new = rf_model.predict(sample_new)[0]
    prob_new = dict(zip(rf_model.classes_, np.round(rf_model.predict_proba(sample_new)[0] * 100, 2)))
    cell6_out = (
        f"Prediksi Sinyal SmartTrade Zone: {pred_new}\n"
        f"AI Confidence Score (%): {prob_new}"
    )

    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "colab": {"name": "SmartTrade_Zone_Klasifikasi_100_Data_M5_Colab.ipynb", "provenance": []},
            "kernelspec": {"display_name": "Python 3", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10.6"},
        },
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# **PROYEK INTELLIGENT SYSTEM: KLASIFIKASI SINYAL TRADING XAU/USD (SMARTTRADE ZONE)**\n",
                    "---\n",
                    "- **Pembuat:** Fikri Adam\n",
                    "- **Mata Kuliah:** Intelligent System (Kelas C)\n",
                    "- **Dosen Pengampu:** Desti Fitriati, S.Kom., M.Kom.\n",
                    "- **Institusi:** Program Studi Teknik Informatika, Fakultas Teknik, Universitas Pancasila (2026)\n",
                    "- **Dataset:** 100 Data Klasifikasi Sinyal XAU/USD **Timeframe M5 (5 Menit)** (3 Kelas: `BUY`, `SELL`, `WAIT`)\n",
                    "- **Algoritma Utama:** **Random Forest Classifier** (dibandingkan dengan *Decision Tree CART* & *K-NN*)\n",
                ],
            },
            {
                "cell_type": "code", "execution_count": 1, "metadata": {},
                "outputs": [txt_output("Library Python & Scikit-Learn siap digunakan di Google Colab!")],
                "source": [l + '\n' for l in cell1_code.splitlines()],
            },
            {
                "cell_type": "markdown", "metadata": {},
                "source": ["## **1. Pemuatan & Eksplorasi 100 Data Klasifikasi XAU/USD**"],
            },
            {
                "cell_type": "code", "execution_count": 2, "metadata": {},
                "outputs": [txt_output(cell2_out)],
                "source": [l + '\n' for l in cell2_code.splitlines()],
            },
            {
                "cell_type": "code", "execution_count": 3, "metadata": {},
                "outputs": [img_output(dist_paths['light'])],
                "source": [l + '\n' for l in cell3_code.splitlines()],
            },
            {
                "cell_type": "markdown", "metadata": {},
                "source": ["## **2. Pelatihan Model & Perbandingan Algoritma (Random Forest vs Decision Tree vs K-NN)**"],
            },
            {
                "cell_type": "code", "execution_count": 4, "metadata": {},
                "outputs": [txt_output(cell4_out)],
                "source": [l + '\n' for l in cell4_code.splitlines()],
            },
            {
                "cell_type": "markdown", "metadata": {},
                "source": ["## **3. Evaluasi Akhir Model (Confusion Matrix & Feature Importance)**"],
            },
            {
                "cell_type": "code", "execution_count": 5, "metadata": {},
                "outputs": [img_output(cm_paths['light']), img_output(fi_paths['light'])],
                "source": [l + '\n' for l in cell5_code.splitlines()],
            },
            {
                "cell_type": "markdown", "metadata": {},
                "source": ["## **4. Uji Inferensi Real-Time pada SmartTrade Zone Signal**"],
            },
            {
                "cell_type": "code", "execution_count": 6, "metadata": {},
                "outputs": [txt_output(cell6_out)],
                "source": [l + '\n' for l in cell6_code.splitlines()],
            },
        ],
    }

    IPYNB_PATH.write_text(json.dumps(nb, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
